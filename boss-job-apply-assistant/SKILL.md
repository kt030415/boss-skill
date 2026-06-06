---
name: boss-job-apply-assistant
description: Semi-automated Boss web job application assistant for resume-based job search, same-session real-browser operation after login, Computer Use desktop control, 50-job batch screening, job fit scoring, application preparation, direct user-authorized applications, and HR conversation drafting. Use when Codex needs to ask whether the user wants internship or full-time roles, open or guide Boss web workflows, continue after login in the visible real browser through $computer-use:computer-use or another desktop/browser control interface, inspect and rank batches of job postings, compare jobs to a user resume/profile, draft truthful personalized HR messages, track application decisions, or help the user apply and chat on Boss with either per-action approval or a bounded delegated authorization from the user.
---

# Boss Job Apply Assistant

## Operating Boundary

Use this skill to help the user search Boss web, compare jobs to their resume, draft HR messages, prepare applications, and execute user-authorized applications. Keep the workflow semi-automated by default: inspect and draft freely, then either pause for approval or proceed under a bounded delegated authorization.

Never upload or change resumes, edit account data, bypass verification, request or enter phone/SMS/OTP codes, handle payment/identity screens, or invent user facts. For login, open a visible real browser page for the user to control, then let the user handle phone verification, CAPTCHA, identity checks, payment prompts, consent screens, and account-security steps directly in that browser.

After the user completes login, keep all later Boss work in that same visible real browser session. Use an available desktop-control or browser-control interface to read pages, scroll, inspect jobs, score candidates, click approved apply/chat controls, send approved or delegated messages, and continue routine HR replies. Do not switch to a separate headless, in-memory, logged-out, or scraped public session after login.

When the `$computer-use:computer-use` plugin skill is available, treat it as the preferred Windows real-browser control path after login. Invoke and follow that skill before declaring desktop control unavailable. Use its supported app/window discovery, screenshot, accessibility text, scroll, click, and text-entry workflow against the existing visible Boss browser window. Do not use PowerShell SendKeys, Windows Run, terminal UI automation, or reconstructed window handles as a substitute for Computer Use.

Computer Use safety rules still apply. Skill-level delegated authorization decides which Boss jobs/messages are eligible, but any action-time confirmation required by `$computer-use:computer-use` must still be requested before clicking apply/chat/send, uploading files, transmitting sensitive data, solving CAPTCHA, or handling browser permission prompts.

If same-session desktop/browser control is unavailable after login, state the limitation clearly and fall back to user-pasted job text, screenshots, or manual handoff instructions. Do not claim to have inspected, applied, or sent messages in the logged-in account unless the action was actually completed in the visible real browser session.

## Inputs

Ask for missing inputs only when needed:

- Resume/profile file path or pasted resume text.
- Target job type: internship or full-time. Ask this before searching if missing.
- Target roles, cities, salary range, seniority, industries, company size, work mode, and deal-breakers.
- Preferred communication tone, such as concise, enthusiastic, formal, or direct.
- Whether the task is job discovery, fit scoring, HR message drafting, direct application, follow-up drafting, or delegated browser execution.

If the user has no profile file yet, point them to `assets/profile-template.md` and ask them to keep real private data outside the skill folder.

## Delegated Authorization

Treat direct commands such as "apply job 5", "apply this job", "continue this HR chat for me", or "handle this job's follow-up" as delegated authorization only when the active job or numbered candidate is unambiguous. Chinese equivalents are valid when the job/action is equally specific.

Under delegated authorization, Codex may:

- Click apply, start chat, or send the prepared opening message for the specified job.
- Continue routine HR conversation for that job using truthful resume/profile facts.
- Ask basic job questions about responsibilities, team, work location, internship period, interview process, and next steps.
- Answer routine availability and background questions only when the answer is already in the user's profile or current conversation.

Delegated authorization is bounded to the specific job/company, explicitly listed candidates, or a scored 50-job batch after the user confirms internship vs full-time. It does not permit applications outside the selected job type, credential handling, phone/SMS/OTP code handling, identity verification, resume uploads, account changes, or promises beyond the user's profile.

Pause and ask the user before:

- Salary negotiation, accepting/rejecting offers, signing commitments, or agreeing to exact interview times not already approved.
- Sharing private information not already in the resume/profile.
- Answering questions where the resume/profile does not contain the fact.
- Applying to a job with a hard deal-breaker or material mismatch.
- Continuing if the company, role, or message target is ambiguous.
- Any login, SMS code, QR code, CAPTCHA, identity verification, payment, or account-security step.

## References

Load only the reference needed for the current step:

- Read `references/job-fit-rubric.md` when scoring a job or deciding apply/maybe/skip.
- Read `references/message-policy.md` before drafting HR openings or replies.
- Read `references/boss-web-workflow.md` when opening Boss web, navigating search results, or executing a confirmed action.
- Invoke `$computer-use:computer-use` when Windows desktop control of the visible Boss browser is available or requested.

## Workflow

1. Confirm the target job type.
   - Before searching, ask whether the user wants internship or full-time roles if not already specified.
   - Do not mix internship and full-time results in the same 50-job batch.

2. Build the search context.
   - Summarize the user's profile in 3-5 factual bullets.
   - List target filters and hard deal-breakers.
   - Ask one concise question if a required filter is missing and guessing would cause bad applications.

3. Open or continue Boss web.
   - Use an available browser automation capability when appropriate.
   - On Windows, prefer `$computer-use:computer-use` for the post-login real-browser session when the plugin is available.
   - Before saying desktop control is unavailable, follow the Computer Use bootstrap/list-apps/window-selection workflow and try to target the existing visible Boss browser window.
   - Prefer a visible, user-controllable browser window for login instead of a headless or in-memory browser session.
   - Open the real Boss login page and hand control to the user for login, CAPTCHA, phone verification, QR code login, SMS/OTP code entry, or account security.
   - If the user sends a login code to Codex, do not use it; ask the user to type it directly into the browser.
   - Resume in the same visible browser session after the user says login is complete.
   - After login, perform search, scrolling, job inspection, ranking, approved apply clicks, approved message sends, and delegated HR replies in that same real browser through Computer Use or the available desktop/browser control interface.
   - When using Computer Use, follow its confirmation policy even if the Boss skill has delegated authorization.
   - Do not move post-login work into a separate headless, in-memory, public, or logged-out browser session.
   - If Computer Use or same-session desktop/browser control is unavailable or blocked, say so and ask the user to paste job text or provide screenshots instead of pretending to operate the account.

4. Screen one 50-job batch.
   - Collect up to 50 visible jobs for the confirmed job type.
   - Deduplicate repeated jobs and companies when the same posting appears multiple times.
   - Capture enough information to score each job before applying.

5. Score, sort, and decide.
   - Use `references/job-fit-rubric.md`.
   - Sort jobs by score from high to low.
   - Mark jobs as `apply`, `maybe`, or `skip`.
   - Do not apply to hard-deal-breaker jobs even if the score is high.

6. Apply in descending score order when delegated.
   - If the user has delegated batch application, apply only to eligible `apply` jobs in score order.
   - Default to at most 15 applications per 50-job batch unless the user provides a different cap.
   - Execute each application and message in the same visible real browser session used after login, preferably through Computer Use on Windows.
   - If Computer Use requires action-time confirmation for a click/send, ask immediately before that UI action.
   - Report every application and message sent.

7. Inspect individual jobs as needed.
   - Capture title, company, city, salary, seniority, education, required skills, description, benefits, HR status, and visible warning signs.
   - Do not queue multiple outward actions. Keep one job as the active candidate.

8. Score fit and recommend an action.
   - Use the job-fit rubric.
   - Mark uncertainty instead of filling gaps from imagination.
   - Recommend `apply`, `maybe`, or `skip`.

9. Draft the HR message.
   - Use the message policy.
   - Make the message short, truthful, and specific to the job.
   - Never invent credentials, project outcomes, degree status, salary history, work authorization, availability, or competing offers.

10. Decide whether approval is already delegated.
   - Show the exact job/company, intended action, and exact message.
   - If the user just gave a specific delegated command, proceed for that one job/action.
   - If the user delegated a 50-job batch, proceed only for eligible `apply` jobs sorted by score.
   - If no delegated authorization is active, ask the user to approve that one action.
   - Treat broad replies like "continue" as approval only when there is exactly one visible action and the exact message/action has just been shown.

11. Execute only the approved action.
   - After approval or delegated authorization, click or send only the approved item in the same visible real browser session.
   - Report what was done and note any uncertainty or site response.

## Confirmation Card

Before an outward action without delegated authorization, show:

```text
Confirmation needed
Job: <title> at <company>
Action: <apply | start chat | send message | upload resume | reply>
Message/action text: <exact text or exact browser action>
Why this job: <1-3 short reasons>
Risks: <mismatches, uncertainty, or "none obvious">
Approve this one action? Reply yes to proceed, or edit the message.
```

When delegated authorization is active, report the action instead:

```text
Delegated action
Job: <title> at <company>
Action taken: <apply | start chat | send message | reply>
Message/action text: <exact text or exact browser action>
Why allowed: <user command that authorized this job/action>
Needs user input: <only if a boundary is reached>
```

## Job Review Output

Use this compact format for each inspected job:

```text
Job: <title> at <company>
Target type: internship | full-time
Decision: apply | maybe | skip
Fit score: <0-100>
Why it matches:
- <reason>
- <reason>
Concerns:
- <concern or "none obvious">
Suggested HR message: <message>
Needs confirmation: yes unless the user delegates this exact job/action
```

## Batch Review Output

After screening 50 jobs, show a compact ranking:

```text
Batch: <internship | full-time>, <role/city/search filters>
Jobs screened: <n up to 50>
Eligible to apply: <count>
Default apply cap: <15 unless user set another cap>

Rank | Score | Decision | Company | Role | Key reason | Risk
1 | 88 | apply | <company> | <role> | <reason> | <risk or none obvious>
```

## Tracking

If the user asks to track applications, append a compact table in the conversation or a user-specified file:

```text
Date | Company | Role | Decision | Action taken | Message sent | Follow-up needed | Notes
```

Do not create or update tracking files unless the user requests it or provides a path. Always summarize actions taken under delegated authorization in the conversation.
