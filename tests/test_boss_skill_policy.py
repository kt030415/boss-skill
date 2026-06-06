from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "boss-job-apply-assistant"
DEFAULT_FOLLOW_UP = "也想进一步了解一下这个岗位主要的数据分析方向、实习周期和后续流程，方便的话可以介绍一下吗？"


def read_text(relative_path):
    return (SKILL / relative_path).read_text(encoding="utf-8")


class BossSkillPolicyTests(unittest.TestCase):
    def test_skill_describes_post_greeting_follow_up_and_reply_boundaries(self):
        text = read_text("SKILL.md")

        self.assertIn("post-greeting follow-up", text)
        self.assertIn("one proactive follow-up", text)
        self.assertIn("same visible real browser session", text)
        self.assertIn("routine HR replies", text)

    def test_message_policy_defines_default_follow_up_and_stop_conditions(self):
        text = read_text("references/message-policy.md")

        self.assertIn(DEFAULT_FOLLOW_UP, text)
        self.assertIn("Send at most one proactive follow-up", text)
        self.assertIn("Do not send repeated unsolicited follow-ups", text)
        for phrase in [
            "salary negotiation",
            "start date commitments",
            "identity documents",
            "off-platform",
        ]:
            self.assertIn(phrase, text)

    def test_boss_workflow_covers_additional_applications_and_read_only_reply_check(self):
        text = read_text("references/boss-web-workflow.md")

        self.assertIn("Apply Additional Jobs With Follow-Up", text)
        self.assertIn("Exclude already-contacted companies", text)
        self.assertIn("select 3 additional eligible", text)
        self.assertIn("message-page inspection is read-only", text)
        self.assertIn("close the greet-boss dialog", text)

    def test_follow_up_detection_is_scoped_to_current_conversation(self):
        text = read_text("references/boss-web-workflow.md")

        self.assertIn("current conversation pane", text)
        self.assertIn("Do not use whole-page text", text)
        self.assertIn("left conversation list", text)

    def test_skill_covers_multi_batch_apply_reply_loop_and_f8_stop(self):
        text = read_text("SKILL.md")

        for phrase in [
            "multi-batch application loop",
            "After each completed batch",
            "message page",
            "Press F8 to stop applying",
            "stop flag",
        ]:
            self.assertIn(phrase, text)

    def test_workflow_checks_messages_after_each_batch_and_stops_on_f8(self):
        text = read_text("references/boss-web-workflow.md")

        for phrase in [
            "Batch Apply Loop With Message Check",
            "After each completed application batch",
            "open the message page",
            "reply only when the answer is fully grounded",
            "Check the F8 stop flag before every outward action",
        ]:
            self.assertIn(phrase, text)

    def test_message_policy_allows_delegated_reply_after_batch_reply_scan(self):
        text = read_text("references/message-policy.md")

        for phrase in [
            "Post-Batch Reply Scan",
            "recent HR replies",
            "reply only when the answer is fully grounded",
            "Batch delegation does not authorize risky replies",
        ]:
            self.assertIn(phrase, text)

    def test_skill_allows_preapproved_visible_cdp_browser_launch_for_login(self):
        skill_text = read_text("SKILL.md")
        workflow_text = read_text("references/boss-web-workflow.md")

        for phrase in [
            "pre-authorized local browser launch",
            "launch the visible Chrome/Edge CDP browser without asking for another chat approval",
            "the user still completes Boss login, CAPTCHA, QR, phone verification, and security checks",
        ]:
            self.assertIn(phrase, skill_text)
            self.assertIn(phrase, workflow_text)

    def test_initial_boss_login_open_uses_only_skill_cdp_helper(self):
        skill_text = read_text("SKILL.md")
        workflow_text = read_text("references/boss-web-workflow.md")
        openai_text = read_text("agents/openai.yaml")

        for text in [skill_text, workflow_text, openai_text]:
            self.assertIn("initial Boss login page open", text)
            self.assertIn("use only `scripts/boss_cdp.py launch`", text)
            self.assertIn(
                "do not use Computer Use, Playwright, in-app Browser, window discovery, screenshots, or app listing before the login page is open",
                text,
            )
            self.assertIn("After login", text)

        self.assertNotIn(
            "If Computer Use is unavailable or cannot see an existing Boss browser window",
            skill_text,
        )
        self.assertNotIn("Try visible browser control paths in this order before manual fallback", workflow_text)

    def test_delegated_batches_screen_15_jobs_and_continue_until_f8(self):
        skill_text = read_text("SKILL.md")
        workflow_text = read_text("references/boss-web-workflow.md")
        rubric_text = read_text("references/job-fit-rubric.md")
        openai_text = read_text("agents/openai.yaml")

        for text in [skill_text, workflow_text, rubric_text, openai_text]:
            self.assertIn("15-job batch", text)
            self.assertNotIn("50-job batch", text)

        for phrase in [
            "jobs --limit 15",
            "Continue directly to the next batch without asking for another confirmation",
            "Keep applying batch after batch until F8 is pressed",
            "F8 is the normal manual stop control",
        ]:
            self.assertIn(phrase, skill_text)
            self.assertIn(phrase, workflow_text)

    def test_skill_requires_csv_application_log_to_prevent_restart_duplicates(self):
        skill_text = read_text("SKILL.md")
        workflow_text = read_text("references/boss-web-workflow.md")
        openai_text = read_text("agents/openai.yaml")

        for text in [skill_text, workflow_text, openai_text]:
            self.assertIn("boss_application_log.py", text)
            self.assertIn("boss-applications.csv", text)
            self.assertIn("check the CSV log before applying", text)
            self.assertIn("append the company and role to the CSV log after each successful application", text)
            self.assertIn("skip jobs already present in the CSV log after restart", text)

    def test_skill_prefers_fast_path_cdp_commands_for_delegated_batches(self):
        skill_text = read_text("SKILL.md")
        workflow_text = read_text("references/boss-web-workflow.md")

        for phrase in ["contacts", "inspect-job", "apply-message"]:
            self.assertIn(phrase, skill_text)
            self.assertIn(phrase, workflow_text)

        self.assertIn("Avoid ad hoc CDP snippets", workflow_text)


if __name__ == "__main__":
    unittest.main()
