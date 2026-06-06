import importlib.util
import tempfile
import urllib.error
from pathlib import Path
from types import SimpleNamespace
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "boss-job-apply-assistant"
    / "scripts"
    / "boss_cdp.py"
)


def load_module():
    spec = importlib.util.spec_from_file_location("boss_cdp", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class BossCdpTests(unittest.TestCase):
    def test_launch_browser_starts_visible_browser_and_reports_cdp_version(self):
        cdp = load_module()
        popen_calls = []
        original_find_browser = cdp.find_browser
        original_popen = cdp.subprocess.Popen
        original_http_json = cdp.http_json

        class FakePopen:
            def __init__(self, cmd, stdout=None, stderr=None):
                popen_calls.append({"cmd": cmd, "stdout": stdout, "stderr": stderr})

        def fake_http_json(url, timeout):
            self.assertEqual(url, "http://127.0.0.1:9444/json/version")
            self.assertEqual(timeout, 1)
            return {"Browser": "FakeChrome/1.0"}

        with tempfile.TemporaryDirectory() as profile:
            cdp.find_browser = lambda browser: r"C:\Browser\chrome.exe"
            cdp.subprocess.Popen = FakePopen
            cdp.http_json = fake_http_json
            try:
                result = cdp.launch_browser(
                    SimpleNamespace(
                        browser=None,
                        profile=profile,
                        port=9444,
                        timeout=1,
                        url="https://www.zhipin.com/shanghai/?seoRefer=index",
                    )
                )
            finally:
                cdp.find_browser = original_find_browser
                cdp.subprocess.Popen = original_popen
                cdp.http_json = original_http_json

        self.assertEqual(
            result,
            {
                "ok": True,
                "port": 9444,
                "profile": profile,
                "version": {"Browser": "FakeChrome/1.0"},
            },
        )
        self.assertEqual(len(popen_calls), 1)
        self.assertIn("--remote-debugging-port=9444", popen_calls[0]["cmd"])
        self.assertIn("--new-window", popen_calls[0]["cmd"])
        self.assertEqual(
            popen_calls[0]["cmd"][-1],
            "https://www.zhipin.com/shanghai/?seoRefer=index",
        )

    def test_http_json_wraps_connection_errors_with_context(self):
        cdp = load_module()
        original_urlopen = cdp.urllib.request.urlopen

        def fake_urlopen(url, timeout):
            raise urllib.error.URLError("timed out")

        cdp.urllib.request.urlopen = fake_urlopen

        try:
            with self.assertRaises(cdp.CdpError) as error:
                cdp.http_json("http://127.0.0.1:9/json/list", timeout=0.2)
        finally:
            cdp.urllib.request.urlopen = original_urlopen

        self.assertIn("Could not reach CDP endpoint", str(error.exception))
        self.assertIn("http://127.0.0.1:9/json/list", str(error.exception))

    def test_main_writes_success_json_and_zero_exit_code(self):
        cdp = load_module()
        writes = []

        def fake_run_status(args):
            return {"classification": {"kind": "homepage"}}

        cdp.run_status = fake_run_status
        cdp.write_json = writes.append

        exit_code = cdp.main(["status", "--port", "9333"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(
            writes,
            [{"ok": True, "result": {"classification": {"kind": "homepage"}}}],
        )

    def test_main_writes_error_json_and_nonzero_exit_code(self):
        cdp = load_module()
        writes = []

        def fake_run_status(args):
            raise cdp.CdpError("CDP unavailable")

        cdp.run_status = fake_run_status
        cdp.write_json = writes.append

        exit_code = cdp.main(["status", "--port", "9333"])

        self.assertEqual(exit_code, 1)
        self.assertEqual(writes, [{"ok": False, "error": "CDP unavailable"}])

    def test_wait_for_state_samples_once_even_with_zero_timeout(self):
        cdp = load_module()

        class FakeClient:
            def evaluate(self, expression):
                return {
                    "url": "https://www.zhipin.com/shanghai/?seoRefer=index",
                    "title": "BOSS直聘",
                    "text": "搜索职位、公司",
                    "selectors": {"searchInput": True},
                }

        state = cdp.wait_for_state(
            FakeClient(),
            expected_query="数据分析实习",
            timeout=0,
        )

        self.assertIsInstance(state, dict)
        self.assertEqual(state["classification"]["kind"], "homepage_redirect")

    def test_classifies_homepage_redirect_separately_from_closed_session(self):
        cdp = load_module()

        state = cdp.classify_boss_state(
            url="https://www.zhipin.com/shanghai/?seoRefer=index",
            title="BOSS直聘-找工作BOSS直聘直接谈！招聘求职找工作！",
            text="搜索职位、公司 热门职位 数据分析师 Java 产品经理",
            selectors={"searchInput": True, "jobList": False},
            expected_query="数据分析实习",
        )

        self.assertEqual(state["kind"], "homepage_redirect")
        self.assertIs(state["needs_user"], False)
        self.assertIn("redirect", state["reason"])

    def test_classifies_blank_tab_as_closed_or_lost_control(self):
        cdp = load_module()

        state = cdp.classify_boss_state(
            url="about:blank",
            title="New tab",
            text="",
            selectors={},
            expected_query="数据分析实习",
        )

        self.assertEqual(state["kind"], "lost_control")
        self.assertIs(state["needs_user"], False)

    def test_classifies_security_and_login_as_user_handoff(self):
        cdp = load_module()

        security = cdp.classify_boss_state(
            url="https://www.zhipin.com/web/geek/jobs?_security_check=1",
            title="BOSS直聘",
            text="验证 点击进行安全验证",
            selectors={},
            expected_query="数据分析实习",
        )
        login = cdp.classify_boss_state(
            url="https://www.zhipin.com/web/user/?ka=header-login",
            title="登录",
            text="扫码登录 手机号 验证码",
            selectors={},
            expected_query="数据分析实习",
        )

        self.assertEqual(security["kind"], "security_check")
        self.assertIs(security["needs_user"], True)
        self.assertEqual(login["kind"], "login_required")
        self.assertIs(login["needs_user"], True)

    def test_security_check_takes_precedence_over_login_text(self):
        cdp = load_module()

        state = cdp.classify_boss_state(
            url="https://www.zhipin.com/web/geek/jobs?_security_check=1",
            title="BOSS直聘",
            text="安全验证 验证码登录",
            selectors={"loginDialog": True},
            expected_query="数据分析实习",
        )

        self.assertEqual(state["kind"], "security_check")
        self.assertIs(state["needs_user"], True)

    def test_security_check_url_with_visible_job_list_can_still_be_read(self):
        cdp = load_module()

        state = cdp.classify_boss_state(
            url="https://www.zhipin.com/web/geek/jobs?query=%E6%95%B0%E6%8D%AE&_security_check=1_1780746108161",
            title="「上海招聘」-2026年上海人才招聘信息 - BOSS直聘",
            text="数据分析实习生 5天/周 3个月 本科 得物App 上海 登录账号，查看更多好职位",
            selectors={"jobList": True, "securityCheck": True},
            expected_query="数据分析",
        )

        self.assertEqual(state["kind"], "results")
        self.assertIs(state["needs_user"], False)

    def test_classifies_result_page_when_job_list_or_query_is_visible(self):
        cdp = load_module()

        state = cdp.classify_boss_state(
            url="https://www.zhipin.com/web/geek/jobs?query=%E6%95%B0%E6%8D%AE",
            title="数据分析实习招聘",
            text="数据分析实习 6-8K 上海 Python SQL 立即沟通",
            selectors={"jobList": True},
            expected_query="数据分析实习",
        )

        self.assertEqual(state["kind"], "results")
        self.assertIs(state["needs_user"], False)

    def test_classifies_result_page_with_url_encoded_expected_query(self):
        cdp = load_module()

        state = cdp.classify_boss_state(
            url="https://www.zhipin.com/web/geek/jobs?query=%E6%95%B0%E6%8D%AE%E5%88%86%E6%9E%90%E5%AE%9E%E4%B9%A0&city=101020100",
            title="BOSS直聘",
            text="职位列表",
            selectors={"jobList": False},
            expected_query="数据分析实习",
        )

        self.assertEqual(state["kind"], "results")
        self.assertIs(state["needs_user"], False)

    def test_does_not_classify_jobs_route_as_results_from_search_box_text_only(self):
        cdp = load_module()

        state = cdp.classify_boss_state(
            url="https://www.zhipin.com/web/geek/jobs",
            title="「上海招聘」-2026年上海人才招聘信息 - BOSS直聘",
            text="搜索 数据分析实习 数据分析实习生 推荐 Python(上海)",
            selectors={"searchInput": True, "jobList": False},
            expected_query="数据分析实习",
        )

        self.assertEqual(state["kind"], "homepage")
        self.assertIs(state["needs_user"], False)

    def test_search_button_selector_matches_boss_anchor_button(self):
        cdp = load_module()

        self.assertIn("a.search-btn", cdp.SEARCH_BUTTON_SELECTOR)

    def test_select_search_input_text_focuses_and_selects_visible_input(self):
        cdp = load_module()
        expressions = []

        class FakeClient:
            def evaluate(self, expression):
                expressions.append(expression)
                return {"selected": True}

        result = cdp.select_search_input_text(FakeClient())

        self.assertEqual(result, {"selected": True})
        self.assertIn("document.querySelector", expressions[0])
        self.assertIn(".select()", expressions[0])

    def test_ui_search_falls_back_to_direct_url_when_visible_search_does_not_retain_query(self):
        cdp = load_module()
        calls = []

        class FakeClient:
            def __init__(self):
                self.phase = "initial"

            def evaluate(self, expression):
                if "document.querySelector" in expression and ".select()" in expression:
                    return {"selected": True}
                return {
                    "url": "https://www.zhipin.com/web/geek/jobs",
                    "title": "BOSS直聘",
                    "text": "搜索 数据分析实习 推荐 Python(上海)",
                    "selectors": {"searchInput": True, "searchButton": True, "jobList": True},
                }

            def click_xy(self, x, y):
                calls.append(("click", x, y))

            def insert_text(self, text):
                calls.append(("insert", text))

            def send(self, method, params=None):
                calls.append(("send", method, params or {}))

            def navigate(self, url):
                calls.append(("navigate", url))

        cdp.wait_for_search_input = lambda client, timeout=15.0: {
            "found": True,
            "x": 10,
            "y": 20,
            "selector": "input.input",
        }
        cdp.find_search_button = lambda client: {
            "found": True,
            "x": 30,
            "y": 40,
            "selector": "a.search-btn",
        }
        cdp.wait_for_state = lambda client, expected_query=None, timeout=10.0: {
            "url": cdp.direct_jobs_url(expected_query),
            "title": "BOSS直聘",
            "text": "数据分析实习生",
            "selectors": {"searchInput": True, "searchButton": True, "jobList": True},
            "classification": {"kind": "results", "needs_user": False},
        }

        state = cdp.ui_search(FakeClient(), "数据分析实习", timeout=0)

        self.assertIn(("navigate", cdp.direct_jobs_url("数据分析实习")), calls)
        self.assertEqual(state["searchFallback"], "direct_url_after_ui_noop")
        self.assertEqual(state["classification"]["kind"], "results")

    def test_header_login_entry_does_not_mask_controllable_homepage(self):
        cdp = load_module()

        state = cdp.classify_boss_state(
            url="https://www.zhipin.com/shanghai/?seoRefer=index",
            title="BOSS直聘-找工作BOSS直聘直接谈！招聘求职找工作！",
            text="首页 职位 搜索 登录/注册 热门职位 数据分析师",
            selectors={"searchInput": True, "searchButton": True, "loginDialog": True},
            expected_query="数据分析实习",
        )

        self.assertEqual(state["kind"], "homepage_redirect")
        self.assertIs(state["needs_user"], False)

    def test_pick_page_prefers_zhipin_page_over_blank_tabs(self):
        cdp = load_module()

        page = cdp.pick_page(
            [
                {"type": "page", "url": "about:blank", "title": "New tab"},
                {
                    "type": "page",
                    "url": "https://www.zhipin.com/shanghai/?seoRefer=index",
                    "title": "BOSS直聘",
                },
            ]
        )

        self.assertTrue(page["url"].startswith("https://www.zhipin.com/"))

    def test_extract_visible_jobs_returns_structured_unique_jobs_limited(self):
        cdp = load_module()
        expressions = []

        class FakeClient:
            def evaluate(self, expression):
                expressions.append(expression)
                return [
                    {
                        "title": "数据分析实习生",
                        "company": "NIO蔚来",
                        "location": "上海·嘉定区·安亭",
                        "salary": "190-200元/天",
                        "tags": ["4天/周", "4个月", "本科"],
                        "text": "数据分析实习生 190-200元/天 4天/周 4个月 本科 NIO蔚来 上海·嘉定区·安亭",
                    },
                    {
                        "title": "数据分析实习生",
                        "company": "NIO蔚来",
                        "location": "上海·嘉定区·安亭",
                        "salary": "190-200元/天",
                        "tags": ["4天/周", "4个月", "本科"],
                        "text": "数据分析实习生 190-200元/天 4天/周 4个月 本科 NIO蔚来 上海·嘉定区·安亭",
                    },
                    {
                        "title": "数据挖掘实习生",
                        "company": "小红书",
                        "location": "上海·黄浦区·新天地",
                        "salary": "200-210元/天",
                        "tags": ["5天/周", "3个月", "本科"],
                        "text": "数据挖掘实习生 200-210元/天 5天/周 3个月 本科 小红书 上海·黄浦区·新天地",
                    },
                ]

        jobs = cdp.extract_visible_jobs(FakeClient(), limit=1)

        self.assertEqual(len(jobs), 1)
        self.assertEqual(
            jobs[0],
            {
                "rank": 1,
                "title": "数据分析实习生",
                "company": "NIO蔚来",
                "location": "上海·嘉定区·安亭",
                "salary": "190-200元/天",
                "tags": ["4天/周", "4个月", "本科"],
                "text": "数据分析实习生 190-200元/天 4天/周 4个月 本科 NIO蔚来 上海·嘉定区·安亭",
            },
        )
        self.assertIn(".job-card-wrapper", expressions[0])

    def test_jobs_command_is_exposed_in_cli_parser(self):
        cdp = load_module()

        args = cdp.build_parser().parse_args(["jobs", "--port", "9333", "--limit", "50"])

        self.assertEqual(args.port, 9333)
        self.assertEqual(args.limit, 50)
        self.assertIs(args.func, cdp.run_jobs)

    def test_jobs_command_defaults_to_15_job_batches(self):
        cdp = load_module()

        args = cdp.build_parser().parse_args(["jobs", "--port", "9333"])

        self.assertEqual(args.port, 9333)
        self.assertEqual(args.limit, 15)
        self.assertIs(args.func, cdp.run_jobs)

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

    def test_extract_visible_jobs_strips_salary_from_title_when_dom_uses_title_container(self):
        cdp = load_module()

        class FakeClient:
            def evaluate(self, expression):
                return [
                    {
                        "title": "数据分析实习生\n200-300元/天",
                        "company": "示例公司",
                        "location": "上海",
                        "salary": "200-300元/天",
                        "tags": ["4天/周", "本科"],
                        "text": "数据分析实习生 200-300元/天 4天/周 本科 示例公司 上海",
                    }
                ]

        jobs = cdp.extract_visible_jobs(FakeClient(), limit=50)

        self.assertEqual(jobs[0]["title"], "数据分析实习生")
        self.assertEqual(jobs[0]["salary"], "200-300元/天")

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

    def test_inspect_job_returns_blocker_when_card_is_not_matched(self):
        cdp = load_module()

        class FakeClient:
            def evaluate(self, expression):
                return {"matched": False, "reason": "card not found"}

        result = cdp.inspect_job(FakeClient(), company="不存在", role="数据分析实习生")

        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["reason"], "card not found")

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

    def test_collect_visible_jobs_scrolls_until_limit_and_deduplicates(self):
        cdp = load_module()
        calls = []

        class FakeClient:
            pass

        batches = [
            [
                {
                    "rank": 1,
                    "title": "数据分析实习生",
                    "company": "NIO蔚来",
                    "location": "上海",
                    "salary": "200-300元/天",
                    "tags": ["本科"],
                    "text": "数据分析实习生 200-300元/天 NIO蔚来 上海",
                }
            ],
            [
                {
                    "rank": 1,
                    "title": "数据分析实习生",
                    "company": "NIO蔚来",
                    "location": "上海",
                    "salary": "200-300元/天",
                    "tags": ["本科"],
                    "text": "数据分析实习生 200-300元/天 NIO蔚来 上海",
                },
                {
                    "rank": 2,
                    "title": "数据挖掘实习生",
                    "company": "小红书",
                    "location": "上海",
                    "salary": "200-210元/天",
                    "tags": ["本科"],
                    "text": "数据挖掘实习生 200-210元/天 小红书 上海",
                },
            ],
        ]

        def fake_extract(client, limit=50):
            return batches[min(len(calls), len(batches) - 1)]

        def fake_scroll(client):
            calls.append("scroll")

        original_extract = cdp.extract_visible_jobs
        original_scroll = cdp.scroll_results
        cdp.extract_visible_jobs = fake_extract
        cdp.scroll_results = fake_scroll
        try:
            jobs = cdp.collect_visible_jobs(FakeClient(), limit=2, max_scrolls=3, pause=0)
        finally:
            cdp.extract_visible_jobs = original_extract
            cdp.scroll_results = original_scroll

        self.assertEqual([job["rank"] for job in jobs], [1, 2])
        self.assertEqual([job["company"] for job in jobs], ["NIO蔚来", "小红书"])
        self.assertEqual(calls, ["scroll"])


if __name__ == "__main__":
    unittest.main()
