#!/usr/bin/env python3
"""Control a visible Boss Chrome/Edge session through a local CDP port."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


DEFAULT_HOME = "https://www.zhipin.com/shanghai/?seoRefer=index"
DEFAULT_PROFILE = r"C:\tmp\boss-cdp-profile"
CHROME_PATHS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]
EDGE_PATHS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
SEARCH_INPUT_SELECTOR = 'input[name="query"], input.ipt-search, input[placeholder*="搜索"], input.input'
SEARCH_BUTTON_SELECTOR = 'button.btn-search, .btn-search, button[type="submit"], a.search-btn'
JOB_LIST_SELECTOR = (
    ".job-list-box, .job-list, .job-card-wrapper, .job-card-body, "
    "li.job-card-wrapper, .rec-job-list, .search-job-result"
)
JOB_CARD_SELECTOR = (
    ".job-card-wrapper, li.job-card-wrapper, .job-card-body, "
    ".rec-job-list .job-card-box, .search-job-result .job-card-box, .job-list-box li"
)


class CdpError(RuntimeError):
    pass


def http_json(url: str, timeout: float = 5.0):
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise CdpError(f"Could not reach CDP endpoint {url}: {exc}") from exc


def pick_page(tabs):
    pages = [tab for tab in tabs if tab.get("type") == "page"]
    if not pages:
        raise CdpError("No CDP page targets are available.")

    def score(tab):
        url = tab.get("url", "")
        title = tab.get("title", "")
        if "zhipin.com" in url and url != "about:blank":
            return 0
        if url and url != "about:blank":
            return 1
        if "zhipin" in title.lower():
            return 2
        return 3

    return sorted(pages, key=score)[0]


def find_browser(browser: str | None):
    if browser:
        path = Path(browser)
        if path.exists():
            return str(path)
        raise CdpError(f"Browser executable not found: {browser}")

    for candidate in CHROME_PATHS + EDGE_PATHS:
        if Path(candidate).exists():
            return candidate
    raise CdpError("Chrome or Edge executable not found.")


def launch_browser(args):
    browser = find_browser(args.browser)
    profile = Path(args.profile)
    profile.mkdir(parents=True, exist_ok=True)
    cmd = [
        browser,
        f"--remote-debugging-port={args.port}",
        f"--user-data-dir={str(profile)}",
        "--no-first-run",
        "--no-default-browser-check",
        "--new-window",
        args.url,
    ]
    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.monotonic() + args.timeout
    while time.monotonic() < deadline:
        try:
            version = http_json(f"http://127.0.0.1:{args.port}/json/version", timeout=1)
            return {"ok": True, "port": args.port, "profile": str(profile), "version": version}
        except Exception:
            time.sleep(0.5)
    raise CdpError(f"Browser launched but CDP port {args.port} did not become available.")


class CdpClient:
    def __init__(self, port: int, page=None, timeout: float = 10.0):
        self.port = port
        self.timeout = timeout
        self.page = page
        self.ws = None
        self.seq = 0

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc, tb):
        self.close()

    def connect(self):
        try:
            import websocket
        except ImportError as exc:
            raise CdpError(
                "Python package 'websocket-client' is required for CDP control."
            ) from exc

        if self.page is None:
            tabs = http_json(f"http://127.0.0.1:{self.port}/json/list", timeout=self.timeout)
            self.page = pick_page(tabs)

        ws_url = self.page.get("webSocketDebuggerUrl")
        if not ws_url:
            raise CdpError("Selected CDP page target has no webSocketDebuggerUrl.")

        try:
            self.ws = websocket.create_connection(
                ws_url,
                timeout=self.timeout,
                suppress_origin=True,
            )
        except Exception as exc:
            raise CdpError(f"Could not connect to page CDP websocket: {exc}") from exc

    def close(self):
        if self.ws is not None:
            self.ws.close()
            self.ws = None

    def send(self, method: str, params=None):
        if self.ws is None:
            raise CdpError("CDP websocket is not connected.")
        self.seq += 1
        message = {"id": self.seq, "method": method, "params": params or {}}
        self.ws.send(json.dumps(message))
        while True:
            response = json.loads(self.ws.recv())
            if response.get("id") != self.seq:
                continue
            if "error" in response:
                raise CdpError(f"{method} failed: {response['error']}")
            return response.get("result", {})

    def evaluate(self, expression: str, await_promise: bool = False):
        result = self.send(
            "Runtime.evaluate",
            {
                "expression": expression,
                "awaitPromise": await_promise,
                "returnByValue": True,
            },
        )
        remote = result.get("result", {})
        if "value" in remote:
            return remote["value"]
        if remote.get("subtype") == "null":
            return None
        return remote.get("description")

    def navigate(self, url: str):
        return self.send("Page.navigate", {"url": url})

    def click_xy(self, x: float, y: float):
        self.send(
            "Input.dispatchMouseEvent",
            {"type": "mouseMoved", "x": x, "y": y, "button": "none"},
        )
        self.send(
            "Input.dispatchMouseEvent",
            {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1},
        )
        self.send(
            "Input.dispatchMouseEvent",
            {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1},
        )

    def insert_text(self, text: str):
        self.send("Input.insertText", {"text": text})


def compact_text(text: str, limit: int = 4000) -> str:
    text = " ".join((text or "").split())
    if len(text) <= limit:
        return text
    return text[:limit] + "..."


def get_page_state(client: CdpClient):
    expression = r"""
(() => {
  const has = (selector) => Boolean(document.querySelector(selector));
  const visible = (selector) => {
    const element = document.querySelector(selector);
    if (!element) return false;
    const rect = element.getBoundingClientRect();
    const style = window.getComputedStyle(element);
    return rect.width > 0 && rect.height > 0 && style.visibility !== 'hidden' && style.display !== 'none';
  };
  return {
    url: location.href,
    title: document.title,
    text: document.body ? document.body.innerText : '',
    selectors: {
      searchInput: visible('__SEARCH_INPUT_SELECTOR__'),
      searchButton: visible('__SEARCH_BUTTON_SELECTOR__'),
      jobList: has('__JOB_LIST_SELECTOR__'),
      loginDialog: [
        '.login-dialog',
        '.sign-form',
        '.login-form',
        '.login-box',
        '.login-panel',
        '.account-sign'
      ].some(visible),
      securityCheck: location.href.includes('_security_check')
    }
  };
})()
"""
    expression = (
        expression.replace("__SEARCH_INPUT_SELECTOR__", SEARCH_INPUT_SELECTOR)
        .replace("__SEARCH_BUTTON_SELECTOR__", SEARCH_BUTTON_SELECTOR)
        .replace("__JOB_LIST_SELECTOR__", JOB_LIST_SELECTOR)
    )
    state = client.evaluate(expression)
    state["text"] = compact_text(state.get("text", ""))
    return state


def classify_boss_state(url: str, title: str, text: str, selectors=None, expected_query=None):
    selectors = selectors or {}
    text = text or ""
    title = title or ""
    url = url or ""
    decoded_url = urllib.parse.unquote(url)
    haystack = f"{url}\n{decoded_url}\n{title}\n{text}"
    parsed_url = urllib.parse.urlparse(decoded_url)
    query_params = urllib.parse.parse_qs(parsed_url.query)
    url_query_text = " ".join(value for values in query_params.values() for value in values)
    expected_query_in_url = expected_query and expected_query in url_query_text

    if url == "about:blank" or (not url and not text):
        return {
            "kind": "lost_control",
            "needs_user": False,
            "reason": "The controlled target is blank or closed; reselect a visible Boss tab or relaunch the CDP browser.",
        }

    security_text_visible = any(token in text for token in ["安全验证", "点击进行验证", "拖动滑块"])
    if security_text_visible or ("_security_check" in url and not selectors.get("jobList")):
        return {
            "kind": "security_check",
            "needs_user": True,
            "reason": "Boss is showing a security verification step that the user must complete in the visible browser.",
        }

    if (
        "/web/user" in url
        or (selectors.get("loginDialog") and not selectors.get("searchInput"))
        or any(token in text for token in ["扫码登录", "手机号登录", "验证码登录", "登录后查看"])
    ):
        return {
            "kind": "login_required",
            "needs_user": True,
            "reason": "Boss requires login in the visible browser before automation can continue.",
        }

    if selectors.get("jobList") or (
        "/web/geek/jobs" in url and (not expected_query or expected_query_in_url)
    ):
        return {
            "kind": "results",
            "needs_user": False,
            "reason": "Search results are visible or the jobs route retained the expected query.",
        }

    is_home = any(part in url for part in ["/shanghai/", "/beijing/", "/c101020100/", "/c101010100/"])
    if expected_query and is_home and selectors.get("searchInput") and expected_query not in haystack:
        return {
            "kind": "homepage_redirect",
            "needs_user": False,
            "reason": "The search attempt appears to have redirected to a Boss homepage instead of closing the control session.",
        }

    if selectors.get("searchInput"):
        return {
            "kind": "homepage",
            "needs_user": False,
            "reason": "Boss homepage/search box is controllable; use visible UI search instead of direct jobs URL navigation.",
        }

    return {
        "kind": "unknown",
        "needs_user": False,
        "reason": "Boss page loaded, but the helper could not classify it from visible text and known selectors.",
    }


def wait_for_state(client: CdpClient, expected_query=None, timeout: float = 10.0):
    deadline = time.monotonic() + timeout
    last = None
    while True:
        last = get_page_state(client)
        kind = classify_boss_state(
            last.get("url", ""),
            last.get("title", ""),
            last.get("text", ""),
            last.get("selectors", {}),
            expected_query=expected_query,
        )
        last["classification"] = kind
        if kind["kind"] not in {"unknown"}:
            return last
        if time.monotonic() >= deadline:
            return last
        time.sleep(0.5)


def wait_for_search_input(client: CdpClient, timeout: float = 15.0):
    deadline = time.monotonic() + timeout
    selectors_json = json.dumps(SEARCH_INPUT_SELECTOR.split(", "))
    expression = r"""
(() => {
  const selectors = __SELECTORS_JSON__;
  for (const selector of selectors) {
    const element = document.querySelector(selector);
    if (!element) continue;
    const rect = element.getBoundingClientRect();
    const style = window.getComputedStyle(element);
    if (rect.width > 0 && rect.height > 0 && style.visibility !== 'hidden' && style.display !== 'none') {
      return {
        found: true,
        selector,
        x: rect.left + rect.width / 2,
        y: rect.top + rect.height / 2
      };
    }
  }
  return {found: false};
})()
"""
    expression = expression.replace("__SELECTORS_JSON__", selectors_json)
    while time.monotonic() < deadline:
        info = client.evaluate(expression)
        if info and info.get("found"):
            return info
        time.sleep(0.5)
    raise CdpError("Timed out waiting for a visible Boss search input.")


def select_search_input_text(client: CdpClient):
    selectors_json = json.dumps(SEARCH_INPUT_SELECTOR.split(", "))
    expression = r"""
(() => {
  const selectors = __SELECTORS_JSON__;
  for (const selector of selectors) {
    const element = document.querySelector(selector);
    if (!element) continue;
    const rect = element.getBoundingClientRect();
    const style = window.getComputedStyle(element);
    if (rect.width <= 0 || rect.height <= 0 || style.visibility === 'hidden' || style.display === 'none') {
      continue;
    }
    element.focus();
    element.select();
    return {selected: true, selector};
  }
  return {selected: false};
})()
"""
    expression = expression.replace("__SELECTORS_JSON__", selectors_json)
    return client.evaluate(expression)


def find_search_button(client: CdpClient):
    selectors_json = json.dumps(SEARCH_BUTTON_SELECTOR.split(", "))
    expression = r"""
(() => {
  const selectors = __SELECTORS_JSON__;
  for (const selector of selectors) {
    const element = document.querySelector(selector);
    if (!element) continue;
    const rect = element.getBoundingClientRect();
    const style = window.getComputedStyle(element);
    if (rect.width > 0 && rect.height > 0 && style.visibility !== 'hidden' && style.display !== 'none') {
      return {
        found: true,
        selector,
        x: rect.left + rect.width / 2,
        y: rect.top + rect.height / 2
      };
    }
  }
  return {found: false};
})()
"""
    expression = expression.replace("__SELECTORS_JSON__", selectors_json)
    return client.evaluate(expression)


def ui_search(client: CdpClient, query: str, home_url: str = DEFAULT_HOME, timeout: float = 20.0):
    state = get_page_state(client)
    classification = classify_boss_state(
        state.get("url", ""),
        state.get("title", ""),
        state.get("text", ""),
        state.get("selectors", {}),
        expected_query=query,
    )
    if classification["kind"] in {"lost_control", "security_check", "login_required"}:
        state["classification"] = classification
        return state

    if "zhipin.com" not in state.get("url", ""):
        client.navigate(home_url)
        time.sleep(2)

    info = wait_for_search_input(client, timeout=timeout)
    client.click_xy(info["x"], info["y"])
    selected = select_search_input_text(client)
    if not selected or not selected.get("selected"):
        raise CdpError("Could not select the visible Boss search input text.")
    client.insert_text(query)

    button = find_search_button(client)
    if button and button.get("found"):
        client.click_xy(button["x"], button["y"])
    else:
        client.send("Input.dispatchKeyEvent", {"type": "keyDown", "key": "Enter", "code": "Enter"})
        client.send("Input.dispatchKeyEvent", {"type": "keyUp", "key": "Enter", "code": "Enter"})

    time.sleep(2)
    after_ui = get_page_state(client)
    after_ui["classification"] = classify_boss_state(
        after_ui.get("url", ""),
        after_ui.get("title", ""),
        after_ui.get("text", ""),
        after_ui.get("selectors", {}),
        expected_query=query,
    )
    parsed_url = urllib.parse.urlparse(urllib.parse.unquote(after_ui.get("url", "")))
    query_values = urllib.parse.parse_qs(parsed_url.query).get("query", [])
    if query in query_values or after_ui["classification"]["kind"] in {"lost_control", "security_check", "login_required"}:
        return after_ui

    client.navigate(direct_jobs_url(query))
    time.sleep(2)
    state = wait_for_state(client, expected_query=query, timeout=timeout)
    state["searchFallback"] = "direct_url_after_ui_noop"
    return state


def direct_jobs_url(query: str, city_code: str = "101020100"):
    encoded = urllib.parse.urlencode({"query": query, "city": city_code})
    return f"https://www.zhipin.com/web/geek/jobs?{encoded}"


def normalize_job_text(value):
    return " ".join((value or "").split())


KNOWN_COMPANIES = [
    "携程集团",
    "尼尔森IQ",
    "得物App",
    "bilibili",
    "Shopee",
    "NIO蔚来",
    "字节跳动",
    "小红书",
    "米哈游",
]


def extract_requirement_hints(text: str):
    text = normalize_job_text(text)
    risk_phrases = []
    for phrase in [
        "英语读写良好",
        "英语能力良好",
        "互联网数据分析实习经验",
        "数据分析相关实习经验",
        "A/B Test",
        "因果推断",
        "PSM",
        "DID",
        "硕士",
        "研究生",
        "5天",
        "五天",
    ]:
        if phrase in text and phrase not in risk_phrases:
            risk_phrases.append(phrase)

    day_match = re.search(
        r"(?:每周|一周)?(?:可)?实习\s*([3-5三四五])\s*(?:天|日)(?:及以上|以上|/周)?",
        text,
    )
    duration_match = re.search(r"([3-6三四五六])\s*个月(?:以上|及以上)?", text)

    education = ""
    if "本科或研究生" in text:
        education = "本科或研究生"
    elif "本科" in text:
        education = "本科"
    elif "硕士" in text or "研究生" in text:
        education = "硕士/研究生"

    return {
        "daysPerWeek": f"{day_match.group(1)}天及以上" if day_match else "",
        "duration": f"{duration_match.group(1)}个月以上" if duration_match else "",
        "education": education,
        "riskPhrases": risk_phrases,
    }


def normalize_contact_company(text: str):
    text = normalize_job_text(text)
    for company in KNOWN_COMPANIES:
        if company.lower() in text.lower():
            return company
    cleaned = re.sub(r"^\d{1,2}:\d{2}\s*", "", text)
    cleaned = re.sub(r"\[送达\].*$", "", cleaned)
    cleaned = re.sub(r"^[\u4e00-\u9fa5]{1,4}(先生|女士|HR|hr)", "", cleaned)
    return cleaned[:30].strip()


def strip_salary_from_title(title: str, salary: str):
    title = normalize_job_text(title)
    salary = normalize_job_text(salary)
    if salary and salary in title:
        title = normalize_job_text(title.replace(salary, ""))
    return title


def extract_visible_jobs(client: CdpClient, limit: int = 15):
    selectors_json = json.dumps(JOB_CARD_SELECTOR.split(", "))
    expression = r"""
(() => {
  const selectors = __SELECTORS_JSON__;
  const cards = [];
  const seen = new Set();
  const textOf = (root, selector) => {
    const element = root.querySelector(selector);
    return element ? element.innerText.trim() : '';
  };
  const attrOf = (root, selector, name) => {
    const element = root.querySelector(selector);
    return element ? (element.getAttribute(name) || '').trim() : '';
  };
  const visible = (element) => {
    const rect = element.getBoundingClientRect();
    const style = window.getComputedStyle(element);
    return rect.width > 0 && rect.height > 0 && style.visibility !== 'hidden' && style.display !== 'none';
  };
  for (const selector of selectors) {
    for (const element of document.querySelectorAll(selector)) {
      if (!visible(element)) continue;
      const text = element.innerText ? element.innerText.trim() : '';
      if (!text || text.length < 8) continue;
      const title = textOf(element, '.job-name, .job-card-left .job-name, a[ka*="job-name"]')
        || attrOf(element, '.job-name, a[title]', 'title')
        || textOf(element, '.job-title')
        || text.split('\n')[0].trim();
      const company = textOf(element, '.company-name, .boss-name, .job-card-right .company-name, a[ka*="company"]');
      const location = textOf(element, '.job-area, .job-location, .company-location');
      const salary = textOf(element, '.salary, .job-salary, .red');
      const tags = Array.from(element.querySelectorAll('.tag-list li, .job-info li, .job-card-footer li, .info-desc, .job-tags span'))
        .map((tag) => tag.innerText.trim())
        .filter(Boolean);
      const key = [title, company, location, salary].join('|') || text.slice(0, 120);
      if (seen.has(key)) continue;
      seen.add(key);
      cards.push({title, company, location, salary, tags, text});
    }
  }
  return cards;
})()
"""
    expression = expression.replace("__SELECTORS_JSON__", selectors_json)
    raw_jobs = client.evaluate(expression) or []
    jobs = []
    seen = set()
    for raw in raw_jobs:
        title = strip_salary_from_title(raw.get("title", ""), raw.get("salary", ""))
        company = normalize_job_text(raw.get("company", ""))
        location = normalize_job_text(raw.get("location", ""))
        salary = normalize_job_text(raw.get("salary", ""))
        text = normalize_job_text(raw.get("text", ""))
        tags = [normalize_job_text(tag) for tag in raw.get("tags", []) if normalize_job_text(tag)]
        key = (title, company, location, salary)
        if key in seen:
            continue
        seen.add(key)
        jobs.append(
            {
                "rank": len(jobs) + 1,
                "title": title,
                "company": company,
                "location": location,
                "salary": salary,
                "tags": tags,
                "text": text,
            }
        )
        if len(jobs) >= limit:
            break
    return jobs


def job_key(job):
    return (
        normalize_job_text(job.get("title", "")),
        normalize_job_text(job.get("company", "")),
        normalize_job_text(job.get("location", "")),
        normalize_job_text(job.get("salary", "")),
    )


def scroll_results(client: CdpClient):
    client.evaluate(
        r"""
(() => {
  const candidates = [
    document.querySelector('.search-job-result'),
    document.querySelector('.job-list-box'),
    document.scrollingElement,
    document.documentElement,
    document.body
  ].filter(Boolean);
  const target = candidates.find((element) => element.scrollHeight > element.clientHeight) || window;
  if (target === window) {
    window.scrollBy(0, Math.max(600, window.innerHeight * 0.85));
    return {scrolled: true, target: 'window'};
  }
  target.scrollBy(0, Math.max(600, target.clientHeight * 0.85));
  return {scrolled: true, target: target.className || target.tagName};
})()
"""
    )


def collect_visible_jobs(client: CdpClient, limit: int = 15, max_scrolls: int = 8, pause: float = 0.8):
    collected = []
    seen = set()
    stagnant_scrolls = 0

    for scroll_index in range(max_scrolls + 1):
        before_count = len(collected)
        for job in extract_visible_jobs(client, limit=limit):
            key = job_key(job)
            if key in seen:
                continue
            seen.add(key)
            copied = dict(job)
            copied["rank"] = len(collected) + 1
            collected.append(copied)
            if len(collected) >= limit:
                return collected

        if len(collected) == before_count:
            stagnant_scrolls += 1
        else:
            stagnant_scrolls = 0
        if scroll_index >= max_scrolls or stagnant_scrolls >= 2:
            return collected
        scroll_results(client)
        if pause:
            time.sleep(pause)

    return collected


def read_contacts(client: CdpClient, limit: int = 30):
    expression = r"""
(() => {
  const rowSelectors = ['.user-list .item', '.chat-list .item', '.message-list .item', '.user-item', '.chat-user-list li'];
  const rows = [];
  const visible = (element) => {
    const rect = element.getBoundingClientRect();
    const style = window.getComputedStyle(element);
    return rect.width > 0 && rect.height > 0 && style.visibility !== 'hidden' && style.display !== 'none';
  };
  for (const selector of rowSelectors) {
    for (const element of document.querySelectorAll(selector)) {
      if (!visible(element)) continue;
      const text = (element.innerText || '').trim();
      if (text) rows.push({text});
    }
    if (rows.length) break;
  }
  if (!rows.length) {
    const text = document.body ? document.body.innerText : '';
    return {
      url: location.href,
      title: document.title,
      rows: text.split('\n').filter(Boolean).slice(0, 40).map((line) => ({text: line}))
    };
  }
  return {url: location.href, title: document.title, rows};
})()
"""
    raw = client.evaluate(expression) or {}
    contacts = []
    for row in raw.get("rows", [])[:limit]:
        text = normalize_job_text(row.get("text", ""))
        if not text:
            continue
        contacts.append(
            {
                "company": normalize_contact_company(text),
                "lastMessage": text,
                "status": "sent" if "送达" in text else "",
            }
        )
    return {
        "url": raw.get("url", ""),
        "title": raw.get("title", ""),
        "count": len(contacts),
        "contacts": contacts,
    }


def inspect_job(client: CdpClient, company: str, role: str):
    expression = r"""
(() => {
  const company = __COMPANY__;
  const role = __ROLE__;
  const cards = [...document.querySelectorAll('__JOB_CARD_SELECTOR__')];
  const match = cards.find((element) => {
    const text = element.innerText || '';
    return text.includes(company) && text.includes(role);
  });
  if (!match) return {matched: false, reason: 'card not found'};
  match.scrollIntoView({block: 'center'});
  match.click();
  return {matched: true};
})()
"""
    expression = (
        expression.replace("__COMPANY__", json.dumps(company, ensure_ascii=False))
        .replace("__ROLE__", json.dumps(role, ensure_ascii=False))
        .replace("__JOB_CARD_SELECTOR__", JOB_CARD_SELECTOR)
    )
    opened = client.evaluate(expression)
    if not opened or not opened.get("matched"):
        return {
            "status": "blocked",
            "reason": (opened or {}).get("reason", "card not found"),
        }

    time.sleep(1.5)
    detail = get_page_state(client)
    detail["classification"] = classify_boss_state(
        detail.get("url", ""),
        detail.get("title", ""),
        detail.get("text", ""),
        detail.get("selectors", {}),
    )
    buttons = client.evaluate(
        r"""
(() => [...document.querySelectorAll('button,a,[role=button]')].map((button) => {
  const rect = button.getBoundingClientRect();
  return {
    text: (button.innerText || button.textContent || '').trim(),
    className: String(button.className || ''),
    visible: rect.width > 0 && rect.height > 0 && getComputedStyle(button).display !== 'none' && getComputedStyle(button).visibility !== 'hidden'
  };
}).filter((button) => button.visible && /立即沟通|沟通|投递|发送/.test(button.text)))()
"""
    ) or []
    text = detail.get("text", "")
    return {
        "status": "matched",
        "company": company,
        "role": role,
        "detailText": text,
        "button": {
            "chatAvailable": any(
                button.get("text") == "立即沟通"
                and "disabled" not in button.get("className", "")
                for button in buttons
            ),
            "buttons": buttons,
        },
        "requirements": extract_requirement_hints(text),
        "classification": detail.get("classification", {}),
    }


def apply_message(client: CdpClient, company: str, role: str, message: str):
    inspected = inspect_job(client, company=company, role=role)
    if inspected.get("status") != "matched":
        return inspected
    if not inspected.get("button", {}).get("chatAvailable"):
        return {
            "status": "blocked",
            "reason": "chat button unavailable",
            "company": company,
            "role": role,
        }

    clicked = client.evaluate(
        r"""
(() => {
  const button = [...document.querySelectorAll('a,button,[role=button]')].find((candidate) => {
    const rect = candidate.getBoundingClientRect();
    const text = (candidate.innerText || candidate.textContent || '').trim();
    const className = String(candidate.className || '');
    return text === '立即沟通' && rect.width > 0 && rect.height > 0 && !className.includes('disabled');
  });
  if (!button) return {ok: false, reason: 'active chat button not found'};
  button.click();
  return {ok: true};
})()
"""
    )
    if not clicked or not clicked.get("ok"):
        return {
            "status": "blocked",
            "reason": (clicked or {}).get("reason", "active chat button not found"),
            "company": company,
            "role": role,
        }

    time.sleep(2)
    client.evaluate(
        r"""
(() => {
  const button = [...document.querySelectorAll('button,a,[role=button]')].find((candidate) => {
    const rect = candidate.getBoundingClientRect();
    return /继续沟通/.test((candidate.innerText || candidate.textContent || '').trim()) && rect.width > 0 && rect.height > 0;
  });
  if (button) button.click();
  return {clicked: Boolean(button)};
})()
"""
    )
    time.sleep(2)

    send_expression = r"""
(async () => {
  const company = __COMPANY__;
  const message = __MESSAGE__;
  const pageText = document.body ? document.body.innerText : '';
  if (!pageText.includes(company)) return {ok: false, reason: 'active chat target mismatch'};
  const input = document.querySelector('.chat-input[contenteditable="true"], [contenteditable="true"].chat-input, .chat-input');
  if (!input) return {ok: false, reason: 'chat input not found'};
  input.focus();
  document.execCommand('insertText', false, message);
  input.dispatchEvent(new InputEvent('input', {bubbles: true, inputType: 'insertText', data: message}));
  await new Promise((resolve) => setTimeout(resolve, 300));
  const send = [...document.querySelectorAll('button,a,[role=button]')].find((candidate) => {
    const rect = candidate.getBoundingClientRect();
    return (candidate.innerText || candidate.textContent || '').trim() === '发送' && rect.width > 0 && rect.height > 0;
  });
  if (!send) return {ok: false, reason: 'send button not found'};
  if (String(send.className || '').includes('disabled') || send.disabled) return {ok: false, reason: 'send button disabled'};
  send.click();
  return {ok: true};
})()
"""
    send_expression = send_expression.replace(
        "__COMPANY__",
        json.dumps(company, ensure_ascii=False),
    ).replace("__MESSAGE__", json.dumps(message, ensure_ascii=False))
    sent = client.evaluate(send_expression, await_promise=True)
    if not sent or not sent.get("ok"):
        return {
            "status": "blocked",
            "reason": (sent or {}).get("reason", "message send failed"),
            "company": company,
            "role": role,
        }
    return {
        "status": "sent",
        "company": company,
        "role": role,
        "defaultGreetingSent": True,
        "followUpSent": True,
        "message": message,
    }


def run_status(args):
    tabs = http_json(f"http://127.0.0.1:{args.port}/json/list", timeout=args.timeout)
    page = pick_page(tabs)
    with CdpClient(args.port, page=page, timeout=args.timeout) as client:
        state = get_page_state(client)
    state["selectedPage"] = {key: page.get(key) for key in ["id", "title", "url"]}
    state["classification"] = classify_boss_state(
        state.get("url", ""),
        state.get("title", ""),
        state.get("text", ""),
        state.get("selectors", {}),
        expected_query=args.query,
    )
    return state


def run_search(args):
    with CdpClient(args.port, timeout=args.timeout) as client:
        return ui_search(client, args.query, home_url=args.home_url, timeout=args.timeout)


def run_direct(args):
    with CdpClient(args.port, timeout=args.timeout) as client:
        client.navigate(direct_jobs_url(args.query, city_code=args.city_code))
        time.sleep(2)
        return wait_for_state(client, expected_query=args.query, timeout=args.timeout)


def run_jobs(args):
    with CdpClient(args.port, timeout=args.timeout) as client:
        state = wait_for_state(client, timeout=args.timeout)
        if state.get("classification", {}).get("kind") != "results":
            raise CdpError(
                f"Visible Boss page is not a results page: {state.get('classification', {}).get('kind', 'unknown')}"
            )
        jobs = collect_visible_jobs(
            client,
            limit=args.limit,
            max_scrolls=args.max_scrolls,
            pause=args.pause,
        )
        return {
            "url": state.get("url", ""),
            "title": state.get("title", ""),
            "classification": state.get("classification", {}),
            "limit": args.limit,
            "count": len(jobs),
            "jobs": jobs,
        }


def run_contacts(args):
    with CdpClient(args.port, timeout=args.timeout) as client:
        return read_contacts(client, limit=args.limit)


def run_inspect_job(args):
    with CdpClient(args.port, timeout=args.timeout) as client:
        return inspect_job(client, company=args.company, role=args.role)


def run_apply_message(args):
    with CdpClient(args.port, timeout=args.timeout) as client:
        return apply_message(
            client,
            company=args.company,
            role=args.role,
            message=args.message,
        )


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    launch = subparsers.add_parser("launch", help="Launch a visible Chrome/Edge with a CDP port.")
    launch.add_argument("--port", type=int, default=9333)
    launch.add_argument("--profile", default=DEFAULT_PROFILE)
    launch.add_argument("--browser", default=os.environ.get("BOSS_BROWSER"))
    launch.add_argument("--url", default=DEFAULT_HOME)
    launch.add_argument("--timeout", type=float, default=15.0)
    launch.set_defaults(func=launch_browser)

    status = subparsers.add_parser("status", help="Read and classify the visible Boss page.")
    status.add_argument("--port", type=int, default=9333)
    status.add_argument("--query", default="")
    status.add_argument("--timeout", type=float, default=10.0)
    status.set_defaults(func=run_status)

    search = subparsers.add_parser("search", help="Search Boss through the visible homepage UI.")
    search.add_argument("query")
    search.add_argument("--port", type=int, default=9333)
    search.add_argument("--home-url", default=DEFAULT_HOME)
    search.add_argument("--timeout", type=float, default=20.0)
    search.set_defaults(func=run_search)

    direct = subparsers.add_parser("direct", help="Diagnostic direct jobs URL navigation.")
    direct.add_argument("query")
    direct.add_argument("--port", type=int, default=9333)
    direct.add_argument("--city-code", default="101020100")
    direct.add_argument("--timeout", type=float, default=10.0)
    direct.set_defaults(func=run_direct)

    jobs = subparsers.add_parser("jobs", help="Read visible Boss job cards without outward actions.")
    jobs.add_argument("--port", type=int, default=9333)
    jobs.add_argument("--limit", type=int, default=15)
    jobs.add_argument("--max-scrolls", type=int, default=8)
    jobs.add_argument("--pause", type=float, default=0.8)
    jobs.add_argument("--timeout", type=float, default=10.0)
    jobs.set_defaults(func=run_jobs)

    contacts = subparsers.add_parser("contacts", help="Read recent Boss message contacts for duplicate skipping.")
    contacts.add_argument("--port", type=int, default=9333)
    contacts.add_argument("--limit", type=int, default=30)
    contacts.add_argument("--timeout", type=float, default=10.0)
    contacts.set_defaults(func=run_contacts)

    inspect_job = subparsers.add_parser("inspect-job", help="Open and inspect one visible Boss job card.")
    inspect_job.add_argument("--port", type=int, default=9333)
    inspect_job.add_argument("--company", required=True)
    inspect_job.add_argument("--role", required=True)
    inspect_job.add_argument("--timeout", type=float, default=10.0)
    inspect_job.set_defaults(func=run_inspect_job)

    apply_message = subparsers.add_parser(
        "apply-message",
        help="Apply/start chat for one verified job and send a delegated message.",
    )
    apply_message.add_argument("--port", type=int, default=9333)
    apply_message.add_argument("--company", required=True)
    apply_message.add_argument("--role", required=True)
    apply_message.add_argument("--message", required=True)
    apply_message.add_argument("--timeout", type=float, default=10.0)
    apply_message.set_defaults(func=run_apply_message)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = args.func(args)
    except Exception as exc:
        write_json({"ok": False, "error": str(exc)})
        return 1
    write_json({"ok": True, "result": result})
    return 0


def write_json(value):
    payload = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    sys.stdout.buffer.write(payload.encode("utf-8"))


if __name__ == "__main__":
    raise SystemExit(main())
