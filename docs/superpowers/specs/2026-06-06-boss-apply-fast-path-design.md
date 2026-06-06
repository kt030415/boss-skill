# Boss Apply Fast Path Design

## Problem

The first real Boss application run worked, but the application phase was slow. The existing CDP helper can launch, classify, search, and read job cards, but it cannot perform the repeated delegated workflow steps directly. As a result, each application required ad hoc CDP snippets to open a job, inspect details, click `立即沟通`, handle the `继续沟通` dialog, open chat, verify the target, send a follow-up, and append the CSV log.

The optimized workflow should keep the same safety boundaries while reducing repeated tool turns.

## Goals

- Add a fast path for delegated Boss application batches in the same visible authenticated browser session.
- Pre-filter already-contacted companies before outward actions.
- Inspect finalist job details quickly enough to catch hard requirements before applying.
- Apply and send truthful delegated messages with one reusable command per job.
- Return structured results so Codex can summarize, log, skip, or stop without parsing long page text manually.

## Non-Goals

- Do not bypass login, CAPTCHA, phone verification, QR login, security checks, or Boss platform restrictions.
- Do not call private Boss backend APIs or mutate hidden application state.
- Do not upload or change resumes.
- Do not send ungrounded claims, salary negotiation, identity information, or off-platform contact details.
- Do not replace the visible authenticated browser session with a headless or separate context.

## Approach

Extend `boss-job-apply-assistant/scripts/boss_cdp.py` with three command groups that reuse its existing CDP client and visible-page selectors:

1. `contacts`
2. `inspect-job`
3. `apply-message`

This keeps browser control in one script, avoids repeated throwaway snippets, and lets tests cover the expected command behavior.

## Commands

### `contacts`

Purpose: read the visible Boss message list before a delegated batch so already-contacted companies can be skipped early.

Example:

```bash
python boss_cdp.py contacts --port 9333 --limit 30
```

Output:

```json
{
  "ok": true,
  "result": {
    "url": "https://www.zhipin.com/web/geek/chat",
    "count": 12,
    "contacts": [
      {
        "company": "携程集团",
        "recruiter": "徐先生",
        "title": "高级数据分析经理",
        "lastMessage": "送达 ...",
        "status": "sent"
      }
    ]
  }
}
```

Behavior:

- Navigate to or read the Boss message page in the same visible CDP session.
- Extract recent conversation rows from visible text/DOM.
- Normalize company names for skip checks.
- Return `classification` if login, security, or lost-control states appear.

### `inspect-job`

Purpose: open a visible job card and return enough detail for scoring and safety checks before an outward action.

Example:

```bash
python boss_cdp.py inspect-job --port 9333 --company 携程集团 --role 数据分析实习生
```

Output:

```json
{
  "ok": true,
  "result": {
    "matched": true,
    "company": "携程集团",
    "role": "数据分析实习生",
    "detailText": "...",
    "button": {"chatAvailable": true, "text": "立即沟通"},
    "requirements": {
      "daysPerWeek": "4天及以上",
      "duration": "3个月以上",
      "education": "本科或研究生",
      "riskPhrases": ["互联网公司数据分析相关实习经验", "A/B Test", "因果推断"]
    },
    "classification": {"kind": "results"}
  }
}
```

Behavior:

- Find the visible job card by company and role.
- Scroll it into view, click it, and read the detail pane.
- Extract simple hard-condition hints with deterministic phrase matching:
  - days per week
  - duration
  - education
  - language requirements
  - prior internship requirements
  - degree mismatch
  - salary text
- Return a blocker instead of acting when the matching job is ambiguous.

### `apply-message`

Purpose: perform one delegated, verified outward action for a single job.

Example:

```bash
python boss_cdp.py apply-message --port 9333 --company 尼尔森IQ --role 大数据分析实习生 --message "您好..."
```

Output:

```json
{
  "ok": true,
  "result": {
    "company": "尼尔森IQ",
    "role": "大数据分析实习生",
    "defaultGreetingSent": true,
    "followUpSent": true,
    "message": "您好...",
    "chatUrl": "https://www.zhipin.com/web/geek/chat",
    "status": "sent"
  }
}
```

Behavior:

- Require a specific company, role, and message.
- Re-open or verify the matching job card.
- Click only a visible enabled `立即沟通` button for the verified job.
- If Boss shows `继续沟通`, click it to enter the chat.
- Verify the active chat contains the expected company before sending the message.
- Insert the delegated message into `.chat-input` and click `发送`.
- Return `blocked` if the page shows login, security, unclear target, disabled send, no chat input, or already-contacted evidence.
- Do not append the CSV itself; Codex should append only after a successful result so the existing log script remains the source of truth.

## Optimized Batch Flow

1. Confirm job type and bounded delegation.
2. Clear/start F8 stop handling as today.
3. Run `contacts` once and keep a normalized company skip set.
4. Run `jobs --limit 15`.
5. Filter out CSV duplicates and recent contacts before detailed inspection.
6. Score the remaining jobs from job-card data.
7. Run `inspect-job` only for finalists selected for apply.
8. If hard requirements need user facts, pause once with the specific missing facts.
9. Run `apply-message` for each eligible job in score order.
10. Append successful jobs with `boss_application_log.py add`.
11. Run `contacts` or message-page inspection after the batch and summarize replies/blocks.

## Safety Rules

- The fast path inherits the existing visible-session lock.
- CDP actions must operate only on the visible Boss page selected by the helper.
- The command must not send if the company or role cannot be verified.
- The command must not send more than one delegated follow-up for the same active chat.
- Login, CAPTCHA, QR, SMS/OTP, security checks, identity prompts, payment prompts, file upload, salary negotiation, exact scheduling, and private information still stop the workflow.
- If a default Boss greeting was auto-sent, the delegated message is treated as the single allowed post-greeting follow-up.

## Skill Updates

Update `SKILL.md` and `references/boss-web-workflow.md` to prefer the fast path:

- Use `contacts` before delegated batches.
- Use `inspect-job` for finalist detail checks.
- Use `apply-message` for delegated single-job sends when Computer Use is unavailable but CDP controls the same visible session.
- Avoid ad hoc CDP snippets unless the fast path command is missing or returns a structured blocker.

## Tests

Add tests that verify:

- `boss_cdp.py --help` exposes `contacts`, `inspect-job`, and `apply-message`.
- The skill text references the fast path and avoids ad hoc CDP as the default.
- The message policy still limits follow-ups to one.
- The workflow still requires visible-session verification, CSV logging after success, and F8 checks before outward actions.

Script-level live browser actions cannot be fully unit-tested without Boss, so deterministic tests should focus on argument parsing, helper function behavior, phrase extraction, and policy coverage.

## Success Criteria

- A future delegated application can process a verified job with one `apply-message` command plus one CSV append.
- Already-contacted companies are skipped before detailed inspection.
- Hard-requirement blockers are surfaced before clicking `立即沟通`.
- The workflow remains restart-safe through `boss-applications.csv`.
- No safety boundary is loosened.
