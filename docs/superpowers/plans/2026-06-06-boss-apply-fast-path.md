# Boss Apply Fast Path Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add reusable fast-path Boss CDP commands for contact scanning, job inspection, and delegated message sending.

**Architecture:** Extend the existing `boss_cdp.py` helper instead of adding a new script. Keep deterministic parsing in small Python helpers, keep live browser actions inside command functions, and keep CSV writes in `boss_application_log.py` after successful command results.

**Tech Stack:** Python standard library, existing CDP websocket client, `unittest`, Markdown skill references.

---

### Task 1: Add Fast-Path CLI Contract Tests

**Files:**
- Modify: `tests/test_boss_cdp.py`

- [ ] **Step 1: Write failing parser tests**

Add these tests to `BossCdpTests`:

```python
    def test_fast_path_commands_are_exposed_in_cli_parser(self):
        cdp = load_module()

        contacts = cdp.build_parser().parse_args(["contacts", "--port", "9333", "--limit", "25"])
        inspect_job = cdp.build_parser().parse_args(
            ["inspect-job", "--port", "9333", "--company", "携程集团", "--role", "数据分析实习生"]
        )
        apply_message = cdp.build_parser().parse_args(
            [
                "apply-message",
                "--port",
                "9333",
                "--company",
                "尼尔森IQ",
                "--role",
                "大数据分析实习生",
                "--message",
                "您好",
            ]
        )

        self.assertEqual(contacts.limit, 25)
        self.assertIs(contacts.func, cdp.run_contacts)
        self.assertEqual(inspect_job.company, "携程集团")
        self.assertEqual(inspect_job.role, "数据分析实习生")
        self.assertIs(inspect_job.func, cdp.run_inspect_job)
        self.assertEqual(apply_message.message, "您好")
        self.assertIs(apply_message.func, cdp.run_apply_message)
```

- [ ] **Step 2: Run test to verify RED**

Run:

```bash
python -m unittest tests.test_boss_cdp.BossCdpTests.test_fast_path_commands_are_exposed_in_cli_parser -v
```

Expected: FAIL because `contacts`, `inspect-job`, and `apply-message` are not recognized.

- [ ] **Step 3: Add parser commands**

Modify `build_parser()` in `boss_cdp.py` to add the three subcommands and wire them to functions that will be implemented in later tasks:

```python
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

    apply_message = subparsers.add_parser("apply-message", help="Apply/start chat for one verified job and send a delegated message.")
    apply_message.add_argument("--port", type=int, default=9333)
    apply_message.add_argument("--company", required=True)
    apply_message.add_argument("--role", required=True)
    apply_message.add_argument("--message", required=True)
    apply_message.add_argument("--timeout", type=float, default=10.0)
    apply_message.set_defaults(func=run_apply_message)
```

Add temporary functions above `build_parser()`:

```python
def run_contacts(args):
    raise CdpError("contacts is not implemented yet")


def run_inspect_job(args):
    raise CdpError("inspect-job is not implemented yet")


def run_apply_message(args):
    raise CdpError("apply-message is not implemented yet")
```

- [ ] **Step 4: Run test to verify GREEN**

Run:

```bash
python -m unittest tests.test_boss_cdp.BossCdpTests.test_fast_path_commands_are_exposed_in_cli_parser -v
```

Expected: PASS.

### Task 2: Add Deterministic Parsing Helpers

**Files:**
- Modify: `tests/test_boss_cdp.py`
- Modify: `boss-job-apply-assistant/scripts/boss_cdp.py`

- [ ] **Step 1: Write failing helper tests**

Add these tests:

```python
    def test_extract_requirement_hints_flags_time_degree_and_risk_phrases(self):
        cdp = load_module()

        hints = cdp.extract_requirement_hints(
            "每周可实习 4 天及以上，能保证 3 个月以上。本科或研究生在读，英语读写良好，"
            "有互联网数据分析实习经验和 A/B Test 经验者优先。"
        )

        self.assertEqual(hints["daysPerWeek"], "4天及以上")
        self.assertEqual(hints["duration"], "3个月以上")
        self.assertEqual(hints["education"], "本科或研究生")
        self.assertIn("英语读写良好", hints["riskPhrases"])
        self.assertIn("互联网数据分析实习经验", hints["riskPhrases"])
        self.assertIn("A/B Test", hints["riskPhrases"])

    def test_normalize_contact_company_removes_recruiter_and_status_noise(self):
        cdp = load_module()

        self.assertEqual(
            cdp.normalize_contact_company("23:47 徐先生携程集团高级数据分析经理 [送达] 您好"),
            "携程集团",
        )
        self.assertEqual(
            cdp.normalize_contact_company("20:23 罗女士bilibiliHR [送达] Boss您好"),
            "bilibili",
        )
```

- [ ] **Step 2: Run tests to verify RED**

Run:

```bash
python -m unittest tests.test_boss_cdp.BossCdpTests.test_extract_requirement_hints_flags_time_degree_and_risk_phrases tests.test_boss_cdp.BossCdpTests.test_normalize_contact_company_removes_recruiter_and_status_noise -v
```

Expected: FAIL because helper functions do not exist.

- [ ] **Step 3: Implement helpers**

Add `import re` near the top of `boss_cdp.py`.

Add helpers near `normalize_job_text()`:

```python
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

    day_match = re.search(r"(?:每周|一周)?(?:可)?实习\s*([3-5三四五])\s*(?:天|日)(?:及以上|以上|/周)?", text)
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
```

- [ ] **Step 4: Run helper tests to verify GREEN**

Run the same two tests. Expected: PASS.

### Task 3: Implement `contacts`

**Files:**
- Modify: `tests/test_boss_cdp.py`
- Modify: `boss-job-apply-assistant/scripts/boss_cdp.py`

- [ ] **Step 1: Write failing contacts test**

Add:

```python
    def test_read_contacts_extracts_recent_message_rows(self):
        cdp = load_module()

        class FakeClient:
            def evaluate(self, expression):
                self.expression = expression
                return {
                    "url": "https://www.zhipin.com/web/geek/chat",
                    "title": "BOSS直聘",
                    "rows": [
                        {"text": "23:47 徐先生携程集团高级数据分析经理 [送达] 您好"},
                        {"text": "20:23 罗女士bilibiliHR [送达] Boss您好"},
                    ],
                }

        result = cdp.read_contacts(FakeClient(), limit=30)

        self.assertEqual(result["count"], 2)
        self.assertEqual(result["contacts"][0]["company"], "携程集团")
        self.assertEqual(result["contacts"][1]["company"], "bilibili")
```

- [ ] **Step 2: Run test to verify RED**

Run:

```bash
python -m unittest tests.test_boss_cdp.BossCdpTests.test_read_contacts_extracts_recent_message_rows -v
```

Expected: FAIL because `read_contacts` does not exist.

- [ ] **Step 3: Implement contacts**

Add:

```python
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
    return {url: location.href, title: document.title, rows: text.split('\n').filter(Boolean).slice(0, 40).map((line) => ({text: line}))};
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
    return {"url": raw.get("url", ""), "title": raw.get("title", ""), "count": len(contacts), "contacts": contacts}
```

Replace temporary `run_contacts()` with:

```python
def run_contacts(args):
    with CdpClient(args.port, timeout=args.timeout) as client:
        return read_contacts(client, limit=args.limit)
```

- [ ] **Step 4: Run contacts test to verify GREEN**

Run the contacts test. Expected: PASS.

### Task 4: Implement `inspect-job`

**Files:**
- Modify: `tests/test_boss_cdp.py`
- Modify: `boss-job-apply-assistant/scripts/boss_cdp.py`

- [ ] **Step 1: Write failing inspect test**

Add:

```python
    def test_inspect_job_returns_blocker_when_card_is_not_matched(self):
        cdp = load_module()

        class FakeClient:
            def evaluate(self, expression):
                return {"matched": False, "reason": "card not found"}

        result = cdp.inspect_job(FakeClient(), company="不存在", role="数据分析实习生")

        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["reason"], "card not found")
```

- [ ] **Step 2: Run test to verify RED**

Run:

```bash
python -m unittest tests.test_boss_cdp.BossCdpTests.test_inspect_job_returns_blocker_when_card_is_not_matched -v
```

Expected: FAIL because `inspect_job` does not exist.

- [ ] **Step 3: Implement inspect**

Add:

```python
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
        return {"status": "blocked", "reason": (opened or {}).get("reason", "card not found")}
    time.sleep(1.5)
    detail = get_page_state(client)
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
            "chatAvailable": any(button.get("text") == "立即沟通" and "disabled" not in button.get("className", "") for button in buttons),
            "buttons": buttons,
        },
        "requirements": extract_requirement_hints(text),
        "classification": detail.get("classification", {}),
    }
```

Replace temporary `run_inspect_job()` with:

```python
def run_inspect_job(args):
    with CdpClient(args.port, timeout=args.timeout) as client:
        return inspect_job(client, company=args.company, role=args.role)
```

- [ ] **Step 4: Run inspect test to verify GREEN**

Run the inspect test. Expected: PASS.

### Task 5: Implement `apply-message`

**Files:**
- Modify: `tests/test_boss_cdp.py`
- Modify: `boss-job-apply-assistant/scripts/boss_cdp.py`

- [ ] **Step 1: Write failing apply-message tests**

Add:

```python
    def test_apply_message_blocks_when_inspection_does_not_match(self):
        cdp = load_module()

        class FakeClient:
            pass

        original_inspect = cdp.inspect_job
        cdp.inspect_job = lambda client, company, role: {"status": "blocked", "reason": "card not found"}
        try:
            result = cdp.apply_message(FakeClient(), "不存在", "数据分析实习生", "您好")
        finally:
            cdp.inspect_job = original_inspect

        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["reason"], "card not found")
```

- [ ] **Step 2: Run test to verify RED**

Run:

```bash
python -m unittest tests.test_boss_cdp.BossCdpTests.test_apply_message_blocks_when_inspection_does_not_match -v
```

Expected: FAIL because `apply_message` does not exist.

- [ ] **Step 3: Implement apply-message**

Add:

```python
def apply_message(client: CdpClient, company: str, role: str, message: str):
    inspected = inspect_job(client, company=company, role=role)
    if inspected.get("status") != "matched":
        return inspected
    if not inspected.get("button", {}).get("chatAvailable"):
        return {"status": "blocked", "reason": "chat button unavailable", "company": company, "role": role}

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
        return {"status": "blocked", "reason": (clicked or {}).get("reason", "active chat button not found"), "company": company, "role": role}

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
    sent = client.evaluate(
        r"""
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
""".replace("__COMPANY__", json.dumps(company, ensure_ascii=False)).replace("__MESSAGE__", json.dumps(message, ensure_ascii=False)),
        await_promise=True,
    )
    if not sent or not sent.get("ok"):
        return {"status": "blocked", "reason": (sent or {}).get("reason", "message send failed"), "company": company, "role": role}
    return {"status": "sent", "company": company, "role": role, "defaultGreetingSent": True, "followUpSent": True, "message": message}
```

Replace temporary `run_apply_message()` with:

```python
def run_apply_message(args):
    with CdpClient(args.port, timeout=args.timeout) as client:
        return apply_message(client, company=args.company, role=args.role, message=args.message)
```

- [ ] **Step 4: Run apply-message test to verify GREEN**

Run the apply-message test. Expected: PASS.

### Task 6: Update Skill Workflow Text

**Files:**
- Modify: `boss-job-apply-assistant/SKILL.md`
- Modify: `boss-job-apply-assistant/references/boss-web-workflow.md`
- Modify: `tests/test_boss_skill_policy.py`

- [ ] **Step 1: Write failing policy test**

Add:

```python
    def test_skill_prefers_fast_path_cdp_commands_for_delegated_batches(self):
        skill_text = read_text("SKILL.md")
        workflow_text = read_text("references/boss-web-workflow.md")

        for phrase in ["contacts", "inspect-job", "apply-message"]:
            self.assertIn(phrase, skill_text)
            self.assertIn(phrase, workflow_text)

        self.assertIn("Avoid ad hoc CDP snippets", workflow_text)
```

- [ ] **Step 2: Run policy test to verify RED**

Run:

```bash
python -m unittest tests.test_boss_skill_policy.BossSkillPolicyTests.test_skill_prefers_fast_path_cdp_commands_for_delegated_batches -v
```

Expected: FAIL because the fast-path commands are not documented.

- [ ] **Step 3: Update documentation**

In `SKILL.md` references section, add:

```markdown
- Use `scripts/boss_cdp.py contacts`, `inspect-job`, and `apply-message` as the fast path for delegated CDP batches: scan recent contacts before applying, inspect finalist job details for hard requirements, and execute one verified delegated message in the same visible Boss session.
```

In `references/boss-web-workflow.md` under Ordinary Chrome/Edge CDP Path, add:

```markdown
10. For delegated batches after login, prefer the fast-path commands before writing ad hoc CDP snippets:
    - `contacts --limit 30` to pre-filter already-contacted companies.
    - `inspect-job --company <company> --role <role>` to read finalist details and hard requirements.
    - `apply-message --company <company> --role <role> --message <text>` to click `立即沟通`, handle `继续沟通`, verify the active chat, and send the delegated message once.
    Avoid ad hoc CDP snippets unless a fast-path command is missing or returns a structured blocker.
```

- [ ] **Step 4: Run policy test to verify GREEN**

Run the policy test. Expected: PASS.

### Task 7: Full Verification and Commit

**Files:**
- Verify all changed files.

- [ ] **Step 1: Run all tests**

Run:

```bash
python -m unittest discover -s tests -v
```

Expected: PASS.

- [ ] **Step 2: Run CLI smoke checks**

Run:

```bash
python boss-job-apply-assistant/scripts/boss_cdp.py --help
python boss-job-apply-assistant/scripts/boss_cdp.py contacts --help
python boss-job-apply-assistant/scripts/boss_cdp.py inspect-job --help
python boss-job-apply-assistant/scripts/boss_cdp.py apply-message --help
```

Expected: each command prints usage text and exits 0.

- [ ] **Step 3: Review diff**

Run:

```bash
git diff -- boss-job-apply-assistant/scripts/boss_cdp.py tests/test_boss_cdp.py tests/test_boss_skill_policy.py boss-job-apply-assistant/SKILL.md boss-job-apply-assistant/references/boss-web-workflow.md
```

Expected: diff contains only fast-path command implementation, tests, and workflow docs.

- [ ] **Step 4: Commit**

```bash
git add boss-job-apply-assistant/scripts/boss_cdp.py tests/test_boss_cdp.py tests/test_boss_skill_policy.py boss-job-apply-assistant/SKILL.md boss-job-apply-assistant/references/boss-web-workflow.md docs/superpowers/plans/2026-06-06-boss-apply-fast-path.md
git commit -m "Add Boss CDP apply fast path"
```
