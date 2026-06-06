# Boss Follow-Up Messaging Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add safe post-greeting follow-up and HR reply workflow rules to `boss-job-apply-assistant`, then use the validated skill to apply to 3 more eligible Boss internships.

**Architecture:** This is a policy-first update. Tests assert the skill documents the default follow-up, one-follow-up limit, reply boundaries, and additional-application workflow; the skill and references carry the behavior while scripts remain read-only/browser-control helpers.

**Tech Stack:** Markdown skill files, Python `unittest`, existing `boss_cdp.py`, Boss visible browser/CDP session.

---

### Task 1: Add Policy Regression Test

**Files:**
- Create: `tests/test_boss_skill_policy.py`
- Read: `boss-job-apply-assistant/SKILL.md`
- Read: `boss-job-apply-assistant/references/message-policy.md`
- Read: `boss-job-apply-assistant/references/boss-web-workflow.md`

- [ ] **Step 1: Write the failing test**

Create tests that require:

```python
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


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests.test_boss_skill_policy -v`

Expected: FAIL because the new follow-up terms are not documented yet.

### Task 2: Update Skill Policy Files

**Files:**
- Modify: `boss-job-apply-assistant/SKILL.md`
- Modify: `boss-job-apply-assistant/references/message-policy.md`
- Modify: `boss-job-apply-assistant/references/boss-web-workflow.md`

- [ ] **Step 1: Add minimal policy text**

Update the skill description, delegated authorization section, workflow, and references with:

```text
post-greeting follow-up
one proactive follow-up
也想进一步了解一下这个岗位主要的数据分析方向、实习周期和后续流程，方便的话可以介绍一下吗？
```

Also document the stop conditions and the 3-additional-job workflow from the design.

- [ ] **Step 2: Run policy test**

Run: `python -m unittest tests.test_boss_skill_policy -v`

Expected: PASS.

### Task 3: Validate Existing Tests And Skill

**Files:**
- Read: `tests/test_boss_cdp.py`
- Read: `boss-job-apply-assistant/scripts/boss_cdp.py`

- [ ] **Step 1: Run all unit tests**

Run: `python -m unittest discover -s tests -v`

Expected: all tests pass.

- [ ] **Step 2: Validate skill folder**

Run: `python C:\Users\20307\.codex\skills\.system\skill-creator\scripts\quick_validate.py C:\Users\20307\Documents\boss-skill\boss-job-apply-assistant`

Expected: `Skill is valid!`

### Task 4: Execute Live Boss Additions

**Files:**
- Use: `boss-job-apply-assistant/scripts/boss_cdp.py`

- [ ] **Step 1: Read-only session check**

Run: `python boss-job-apply-assistant\scripts\boss_cdp.py status --port 9333 --query 数据分析实习 --timeout 5`

Expected: classification is `results` or controlled logged-in Boss page, with no login/security blocker.

- [ ] **Step 2: Collect and select candidates**

Use read-only job extraction and exclude already-contacted companies: Shopee, 得物App, bilibili, 百观科技, 长城汽车. Select 3 additional eligible internships.

- [ ] **Step 3: Apply and follow up**

For each selected job in the same visible session:

1. Verify detail pane title and company match.
2. Click `立即沟通`.
3. Confirm greeting was sent.
4. Send the default follow-up only if the chat is clearly for the same company.
5. Close the greet-boss dialog before moving on.
6. Stop for login, security, CAPTCHA, off-platform, privacy, salary, or ambiguous-company prompts.

- [ ] **Step 4: Read reply state and summarize**

Inspect the message page read-only. Report every application, greeting, follow-up, visible reply, and any stop condition.
