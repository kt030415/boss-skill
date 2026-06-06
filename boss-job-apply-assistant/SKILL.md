---
name: boss-job-apply-assistant
description: Semi-automated Boss web job application assistant for resume-based Boss search, CDP-only initial Boss login page open, same-session browser control after login, Computer Use after login, 15-job screening batches, continuous multi-batch application loops, delegated apply/chat actions, CSV logging for restart-safe deduplication, post-greeting follow-up, HR reply checks, and F8 stop control. Use when Codex needs to ask internship vs full-time, open Boss login with only the bundled visible CDP launch helper, hand login/security to the user, continue only in the authenticated visible browser, rank jobs against a resume/profile, draft truthful HR messages, apply in batches under bounded authorization, check messages after each batch, reply safely, append applied companies and roles to boss-applications.csv, skip already-logged jobs after restart, or continue directly to the next batch until F8 is pressed.
---

# Boss Job Apply Assistant

## Operating Boundary

Use this skill to help the user search Boss web, compare jobs to their resume, draft HR messages, prepare applications, and execute user-authorized applications. Keep the workflow semi-automated by default: inspect and draft freely, then either pause for approval or proceed under a bounded delegated authorization.

Never upload or change resumes, edit account data, bypass verification, request or enter phone/SMS/OTP codes, handle payment/identity screens, or invent user facts. For login, open a visible real browser page for the user to control, then let the user handle phone verification, CAPTCHA, identity checks, payment prompts, consent screens, and account-security steps directly in that browser.

Treat this skill as a pre-authorized local browser launch workflow for Boss login. For the initial Boss login page open, use only `scripts/boss_cdp.py launch` from the skill folder to launch the visible Chrome/Edge CDP browser without asking for another chat approval. Do not use Computer Use, Playwright, in-app Browser, window discovery, screenshots, or app listing before the login page is open. This pre-authorization covers only starting a local visible browser and opening Boss; the user still completes Boss login, CAPTCHA, QR, phone verification, and security checks, and it does not authorize applying, sending messages, uploading files, or changing account settings.

Default to full-auto real-browser mode after login. Login creates a session lock. After the user completes login, treat that visible authenticated browser window or tab as the only authoritative Boss context. Keep all later Boss work in that same visible real browser session: search, scrolling, job inspection, scoring, approved apply/chat clicks, approved or delegated message sends, and routine HR replies. Do not switch to a separate headless browser, in-memory browser context, new unverified browser profile, logged-out page, public scrape, HTTP fetch, API shortcut, or mobile mirror for post-login work. A browser-control interface is acceptable only when it controls the same visible authenticated browser surface, not a separate automation-only page.

After login, do not ask the user to provide screenshots or pasted page text as the normal post-login workflow. If one browser-control path fails after login, try another visible real-browser control path before falling back: `$computer-use:computer-use` against an existing Windows browser, the Codex in-app Browser when it can control the visible authenticated tab, a headed persistent Playwright/CLI browser session that the user can see and log into, then an ordinary visible Chrome/Edge profile controlled through a local DevTools/CDP port. The user may need to complete login, CAPTCHA, QR, phone verification, or security checks in that controlled visible session, but after that Codex should continue automatically in the same session without asking for screenshots.

Before taking any post-login Boss action, verify that the current controlled window is the same visible Boss browser session or an explicitly reselected visible Boss browser window that the user confirms is logged in. If session continuity is uncertain, pause and ask the user to bring the logged-in Boss window forward or complete login/security again in the controlled visible browser session. Use screenshots or pasted text only after every controllable real-browser path has failed and the user accepts a manual fallback. Never claim account-side inspection, application, or messaging unless it was completed in the visible authenticated browser session.

When the `$computer-use:computer-use` plugin skill is available, treat it as the preferred Windows real-browser control path after login. Invoke and follow that skill before declaring desktop control unavailable. Use its supported app/window discovery, screenshot, accessibility text, scroll, click, and text-entry workflow against the existing visible Boss browser window. Do not use PowerShell SendKeys, Windows Run, terminal UI automation, or reconstructed window handles as a substitute for Computer Use.

Computer Use safety rules still apply. Skill-level delegated authorization decides which Boss jobs/messages are eligible, but any action-time confirmation required by `$computer-use:computer-use` must still be requested before clicking apply/chat/send, uploading files, transmitting sensitive data, solving CAPTCHA, or handling browser permission prompts.

If the user verifies or logs in inside a browser that Codex cannot control, first ask the user to repeat only the login/security handoff in a controlled visible browser session rather than asking for screenshots. If every same-session desktop/browser control path is unavailable after login, state the limitation clearly and ask whether the user wants a manual fallback using pasted job text, screenshots, or handoff instructions. Do not claim to have inspected, applied, or sent messages in the logged-in account unless the action was actually completed in the visible real browser session.

For delegated bulk runs, use a multi-batch application loop only within the confirmed job type, filters, score threshold, and apply cap. Each batch is a 15-job batch: collect and score at most 15 visible jobs, apply eligible jobs in score order, then inspect the message page for replies from jobs touched in the run. Continue directly to the next batch without asking for another confirmation after the message page check and safe delegated replies are complete. Keep applying batch after batch until F8 is pressed, a hard safety boundary is reached, or no more eligible results are exposed. Press F8 to stop applying. F8 is the normal manual stop control: when possible, start `scripts/boss_stop_hotkey.py listen` before the run, clear the stop flag at the start, and check the stop flag before every outward action and between batches. If F8 is pressed, finish no further applications or messages, summarize what was already done, and ask the user whether to resume later.

Use a persistent CSV application log for every delegated run. The default log is `boss-applications.csv` in the current working directory unless the user gives another path. Before any apply/chat/start action for a job, check the CSV log before applying with `scripts/boss_application_log.py check --log boss-applications.csv --company <company> --role <role>`. If the company and role already exist, skip jobs already present in the CSV log after restart and report the skip. After the browser confirms an application, chat start, or opening message was successfully sent, append the company and role to the CSV log after each successful application with `scripts/boss_application_log.py add --log boss-applications.csv --company <company> --role <role>`, including target type, location, action, or notes when useful. Do not add rows for failed, blocked, ambiguous, or merely drafted applications.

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
- Send one proactive follow-up after the initial greeting for that same specified job when the chat target is unambiguous.
- Continue routine HR conversation for that job using truthful resume/profile facts.
- Ask basic job questions about responsibilities, team, work location, internship period, interview process, and next steps.
- Answer routine availability and background questions only when the answer is already in the user's profile or current conversation.

Delegated authorization is bounded to the specific job/company, explicitly listed candidates, or a scored 15-job batch after the user confirms internship vs full-time. Open-ended bulk delegation authorizes repeated 15-job batches under the same filters until F8 is pressed or a safety boundary is reached. It does not permit applications outside the selected job type, credential handling, phone/SMS/OTP code handling, identity verification, resume uploads, account changes, or promises beyond the user's profile.

Pause and ask the user before:

- Sending more than one proactive follow-up for the same job before HR replies.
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
- For the initial Boss login page open, use only `scripts/boss_cdp.py launch`; do not use Computer Use, Playwright, in-app Browser, window discovery, screenshots, or app listing before the login page is open.
- Use `scripts/boss_cdp.py` from the skill folder after login when Playwright/in-app Browser loses the Boss tab, shows `about:blank`, cannot distinguish search results from a homepage/login/security redirect, or needs a read-only structured snapshot of visible job cards.
- Use `scripts/boss_cdp.py contacts`, `inspect-job`, and `apply-message` as the fast path for delegated CDP batches: scan recent contacts before applying, inspect finalist job details for hard requirements, and execute one verified delegated message in the same visible Boss session.
- Use `scripts/boss_application_log.py` to check `boss-applications.csv` before applying and to append successful company/role applications so restarted runs skip duplicates.
- Use `scripts/boss_stop_hotkey.py` for Windows F8 stop control during delegated batch application. Run `clear` before a new loop, run `listen` in a separate terminal/session when available, and run `status` before every apply/chat/send/reply action.
- Invoke `$computer-use:computer-use` after login when Windows desktop control of the visible Boss browser is available or requested.

## Workflow

1. Confirm the target job type.
   - Before searching, ask whether the user wants internship or full-time roles if not already specified.
   - Do not mix internship and full-time results in the same 15-job batch.

2. Build the search context.
   - Summarize the user's profile in 3-5 factual bullets.
   - List target filters and hard deal-breakers.
   - Ask one concise question if a required filter is missing and guessing would cause bad applications.

3. Open or continue Boss web.
   - For the initial Boss login page open, use only `scripts/boss_cdp.py launch` from the skill folder. Run `python scripts/boss_cdp.py launch --port 9333 --url https://www.zhipin.com/web/user/?ka=header-login` or the same launch command with a user-provided Boss login URL.
   - Do not use Computer Use, Playwright, in-app Browser, window discovery, screenshots, or app listing before the login page is open.
   - This opens only a local visible browser and Boss page; the user still completes Boss login, CAPTCHA, QR, phone verification, and security checks.
   - Open the real Boss login page with the CDP launch helper and hand control to the user for login, CAPTCHA, phone verification, QR code login, SMS/OTP code entry, or account security.
   - If the user sends a login code to Codex, do not use it; ask the user to type it directly into the browser.
   - Resume in the same visible browser session after the user says login is complete.
   - Treat that authenticated browser as locked for the rest of the Boss workflow. If a tool cannot control that same visible session, do not replace it with a new headless, logged-out, public, or scraped session.
   - After login, perform search, scrolling, job inspection, ranking, approved apply clicks, approved message sends, and delegated HR replies in that same real browser through Computer Use or the available desktop/browser control interface.
   - After login, on Windows, prefer `$computer-use:computer-use` for the post-login real-browser session when the plugin is available.
   - After login, before saying desktop control is unavailable, follow the Computer Use bootstrap/list-apps/window-selection workflow and try to target the existing visible Boss browser window.
   - If Computer Use cannot control the browser after login, try the Codex in-app Browser when it controls the same visible tab; if that also fails, create a headed Playwright/CLI browser session and keep using its named session for the task.
   - If Playwright/CLI repeatedly returns `about:blank`, loses its tab, or the site closes the controlled page after login, use the ordinary visible Chrome/Edge CDP session before asking for screenshots.
   - For the Chrome/Edge CDP path after login, prefer the bundled `scripts/boss_cdp.py` helper. Use `status` to classify the current page, `search` to submit through the visible search UI, and `jobs --limit 15` to read structured job cards from the same visible results page without clicking outward actions. For delegated batches after login, use the fast path: `contacts --limit 30` to pre-filter recent contacts, `inspect-job --company <company> --role <role>` to inspect finalist details and hard requirements, and `apply-message --company <company> --role <role> --message <text>` to execute one verified delegated send in the same visible session. If the visible Boss UI accepts the query text but does not refresh the result route, `search` may navigate the same visible CDP page to the equivalent `/web/geek/jobs?query=...` URL and report `searchFallback`. Use `direct` separately for explicit diagnostics. Treat a `homepage_redirect` result as a search/navigation state issue, not a closed control session.
   - Re-check the selected browser window before outward actions and after major navigation, especially if focus changed or multiple browser windows are open.
   - When using Computer Use, follow its confirmation policy even if the Boss skill has delegated authorization.
   - If the user has already logged in or verified in a browser that Codex cannot control, ask them to complete the same login/security step in the controlled visible browser session so the workflow can remain full-auto afterward.
   - If every same-session desktop/browser control path is unavailable or blocked, say so and offer manual fallback with pasted job text or screenshots instead of pretending to operate the account.

4. Screen one 15-job batch.
   - Collect up to 15 visible jobs for the confirmed job type.
   - If the current Boss page exposes fewer than 15 visible result cards, continue with the actual count returned and say that the page did not expose more cards in the controlled session.
   - Deduplicate repeated jobs and companies when the same posting appears multiple times.
   - Check `boss-applications.csv` and mark any company/role already present as `skip` before scoring or applying.
   - Capture enough information to score each job before applying.

5. Score, sort, and decide.
   - Use `references/job-fit-rubric.md`.
   - Sort jobs by score from high to low.
   - Mark jobs as `apply`, `maybe`, or `skip`.
   - Do not apply to hard-deal-breaker jobs even if the score is high.

6. Apply in descending score order when delegated.
   - If the user has delegated batch application, apply only to eligible `apply` jobs in score order.
   - Default to the current 15-job batch as the scoring and application window unless the user provides a different cap.
   - For multi-batch application loop requests, repeat the screen-score-apply cycle automatically while the user authorization remains bounded and the F8 stop flag is clear.
   - Execute each application and message in the same visible real browser session used after login, preferably through Computer Use on Windows.
   - Check the F8 stop flag immediately before every outward action. If it is set, stop before clicking or sending.
   - For every selected job, check the CSV log before applying. If the company and role are already present, skip that job and continue to the next eligible job.
   - After the platform greeting or prepared opening message is sent, send at most one post-greeting follow-up for that exact job when delegated and when the chat target still clearly matches the selected company.
   - After each successful application or chat-start/opening-message send, append the company and role to the CSV log after each successful application.
   - After each completed batch, open the Boss message page in the same visible session, inspect recent HR replies for jobs touched in the run, and reply only when delegated and fully safe under `references/message-policy.md`.
   - Once the message page check and safe delegated replies are complete, continue directly to the next batch without asking for another confirmation unless a stop condition is reached.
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
   - If the user delegated a 15-job batch, proceed only for eligible `apply` jobs sorted by score.
   - If no delegated authorization is active, ask the user to approve that one action.
   - Treat broad replies like "continue" as approval only when there is exactly one visible action and the exact message/action has just been shown.

11. Execute only the approved action.
   - After approval or delegated authorization, click or send only the approved item in the same visible real browser session.
   - If sending a post-greeting follow-up, use `references/message-policy.md`, verify no prior proactive follow-up was sent for that chat, and stop if the active chat target is ambiguous.
   - Report what was done and note any uncertainty or site response.

12. Continue or stop a delegated bulk run.
   - After each completed batch, summarize jobs applied, greetings/follow-ups sent, HR replies found, replies sent, blocked replies, and the current F8 stop flag.
   - Continue directly to the next batch without asking for another confirmation if the user delegated multiple batches or open-ended bulk delivery, the same filters still apply, the message page check is complete, and the F8 stop flag is clear.
   - Stop immediately for a stop flag, login/security prompt, ambiguous chat target, risky HR reply, browser-control loss, exhausted results, or user interruption.
   - On restart, reload `boss-applications.csv` and skip jobs already present in the CSV log after restart before taking any outward action.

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

After screening a 15-job batch, show a compact ranking:

```text
Batch: <internship | full-time>, <role/city/search filters>
Jobs screened: <n up to 15>
Eligible to apply: <count>
Default apply cap: <current 15-job batch unless user set another cap>
F8 stop flag: clear | set

Rank | Score | Decision | Company | Role | Key reason | Risk
1 | 88 | apply | <company> | <role> | <reason> | <risk or none obvious>
```

## Post-Batch Message Output

After each batch, show:

```text
Batch message check
Applications this batch: <count>
Message page checked: yes | no, <reason>
HR replies found: <count>
Replies sent: <count>
Blocked replies needing user input: <count and reason>
CSV log: <path>; skipped already logged: <count>
F8 stop flag: clear | set
Next step: continue next batch automatically | stopped by F8 | needs user input
```

## Tracking

Always use `boss-applications.csv` as the restart-safe application log unless the user provides another CSV path. Store the minimum needed for deduplication: company, role, timestamp, target type, location, action, notes, and a normalized company/role key. This CSV is operational state, not a resume/profile store.

If the user asks to show tracking in the conversation or a user-specified file, use this compact table:

```text
Date | Company | Role | Decision | Action taken | Message sent | Follow-up needed | Notes
```

Do not create or update tracking files unless the user requests it or provides a path. Always summarize actions taken under delegated authorization in the conversation.
