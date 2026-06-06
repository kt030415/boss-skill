# Boss Web Workflow

Use this workflow when the user wants Codex to open or guide Boss web. Respect platform boundaries and user account safety at every step.

## Browser Setup

- For the initial Boss login page open, use only `scripts/boss_cdp.py launch` from the skill folder.
- Do not use Computer Use, Playwright, in-app Browser, window discovery, screenshots, or app listing before the login page is open.
- Prefer a persistent, visible browser session for login. Avoid headless or in-memory browser sessions for login because they may not share the user's authenticated state.
- After login, continue all Boss work in the same visible real browser session through `$computer-use:computer-use` on Windows when available, or another available desktop/browser control interface.
- Treat Boss login setup as a pre-authorized local browser launch: launch the visible Chrome/Edge CDP browser without asking for another chat approval, then hand it to the user.
- This pre-authorization covers only opening a local visible browser and Boss page; the user still completes Boss login, CAPTCHA, QR, phone verification, and security checks.
- Default to full-auto operation after login. Do not ask the user for screenshots or pasted page text when a controllable visible browser session can be used instead.
- After login, try visible browser control paths before manual fallback: `$computer-use:computer-use` against an existing Windows browser, the Codex in-app Browser when it can control the visible tab, a headed Playwright/CLI browser session with a stable named session for the task, then an ordinary visible Chrome/Edge profile controlled through a local DevTools/CDP port.
- Treat the logged-in browser window or tab as a locked session. Do not replace it with a new browser profile, hidden automation context, headless browser, HTTP fetch, public scrape, logged-out page, or mobile mirror for post-login inspection or actions.
- If the user verified or logged in inside a browser Codex cannot control, ask the user to repeat only the login/security step in the controlled visible browser session so Codex can continue automatically after login.
- If no tool can control the same visible authenticated session, stop and report that limitation instead of continuing in another session.
- Ask the user to complete login, QR login, phone verification, CAPTCHA, identity checks, account security, payment, or consent screens.
- Do not request, store, or paste credentials, phone numbers used for login, SMS codes, OTP codes, QR login confirmations, or backup codes.
- If the user sends a login code to Codex, do not use it. Ask the user to enter it directly in the browser and say when login is complete.
- Do not attempt to bypass anti-bot controls, rate limits, page restrictions, or platform safety prompts.

## Login Handoff

When Boss asks for login:

1. For the initial Boss login page open, use only `scripts/boss_cdp.py launch` in the browser session that will be used for later screening:
   - `python scripts/boss_cdp.py launch --port 9333 --url https://www.zhipin.com/web/user/?ka=header-login`
2. Do not use Computer Use, Playwright, in-app Browser, window discovery, screenshots, or app listing before the login page is open.
3. Stop before entering account identifiers or verification codes.
4. Tell the user to type the phone number, SMS code, QR confirmation, or CAPTCHA directly in the visible browser.
5. Resume in that same browser session only after the user says login is complete or the page visibly reaches the job/search experience.
6. After login, record the visible browser window as the post-login Boss session to keep controlling.
7. After login, if the user completed verification in a non-controlled browser, ask them to complete it once in the controlled visible browser session; do not ask for screenshots as the first fallback.
8. After login, if the current automation cannot access any visible real browser, say so and ask whether the user wants manual fallback with pasted job text or screenshots instead of using a separate logged-out session.

## Computer Use Control Path

Use this path after login whenever Windows desktop control is available or the user explicitly asks to allow `$computer-use:computer-use`:

1. Invoke and follow `$computer-use:computer-use` before declaring desktop control unavailable.
2. Use its supported setup flow, then list apps/windows and select the existing visible browser window that contains Boss.
3. Capture the current window state with screenshot and, when useful, accessibility text.
4. Use Computer Use actions for scroll, click, type, and key input against the selected Boss browser window.
5. After each state-changing page transition, refresh the window state before relying on element indexes.
6. Before outward actions, re-check that the selected window is still the visible authenticated Boss session, especially after focus changes or when multiple browser windows are open.
7. Do not automate Boss through PowerShell SendKeys, Windows Run, terminal UI automation, guessed window handles, or unrelated foreground scripting.
8. If Computer Use reports unavailable, stopped, or helper communication failure, report that exact limitation and try another controllable visible real-browser path before offering manual fallback.
9. Respect Computer Use action-time confirmations. Job applications, chat starts, HR messages, uploads, sensitive-data transmission, CAPTCHA solving, and browser permissions may require confirmation even when skill-level delegation is active.

## Headed Playwright Control Path

Use this path after login when Computer Use and the Codex in-app Browser cannot control the needed visible session, but CLI/browser automation is available:

1. Start a headed Playwright/CLI browser with a stable session name only after the initial Boss login page is already open or after login control needs recovery.
2. If login/security is still required in that browser after login recovery, hand CAPTCHA, QR, phone verification, and security checks to the user.
3. After the user completes verification in that Playwright browser, keep using the same named session for search, scrolling, snapshots, job inspection, ranking, approved apply/chat clicks, and delegated messages.
4. Do not ask the user to screenshot the page while the named Playwright session remains controllable.
5. If the user has already verified in another browser, explain that Codex can only automate the controlled session and ask them to repeat the login/security handoff in the headed Playwright browser.
6. If the site repeatedly returns `about:blank`, loses the active tab, or closes the controlled page, try the ordinary Chrome/Edge CDP path before manual fallback.
7. If the site blocks the controlled browser or repeated security checks prevent progress, stop and report the exact limitation.

## Ordinary Chrome/Edge CDP Path

Use this path for the first login launch and for post-login recovery when Playwright-style controlled browsers are unstable but a normal local browser can be launched with a visible profile:

1. For the initial Boss login page open, use only `scripts/boss_cdp.py launch`; do not use Computer Use, Playwright, in-app Browser, window discovery, screenshots, or app listing before the login page is open.
2. Launch a visible Chrome or Edge window with a dedicated local profile and a local DevTools/CDP port. For Boss login setup, this is a pre-authorized local browser launch: launch the visible Chrome/Edge CDP browser without asking for another chat approval.
3. Open Boss in that visible browser and hand login, CAPTCHA, QR, phone verification, and security checks to the user. The user still completes Boss login, CAPTCHA, QR, phone verification, and security checks.
4. Prefer the bundled helper from the skill folder:
   - `python scripts/boss_cdp.py launch --port 9333`
   - `python scripts/boss_cdp.py launch --port 9333 --url https://www.zhipin.com/web/user/?ka=header-login`
   - `python scripts/boss_cdp.py status --port 9333 --query 数据分析实习`
   - `python scripts/boss_cdp.py search 数据分析实习 --port 9333`
   - `python scripts/boss_cdp.py jobs --port 9333 --limit 15`
5. Use CDP only to read visible page text, click visible search controls, type search text, scroll, and inspect resulting page state in the same browser.
6. Do not use CDP to call backend APIs, mutate hidden app state, bypass security checks, or operate a different session.
7. Prefer visible UI search first. If the visible UI accepts the query text but does not refresh the results route, navigate the same visible CDP page to the equivalent `/web/geek/jobs?query=...` URL and report the `searchFallback` marker. Keep separate `direct` command usage for explicit diagnostics because Boss may redirect unauthenticated or risk-scored sessions.
8. Classify the page before declaring failure:
   - `results`: continue collecting jobs in the same visible session.
   - `homepage` or `homepage_redirect`: the control session is still alive; submit the query through the visible search box.
   - `login_required` or `security_check`: pause and ask the user to complete login/security in that visible browser.
   - `lost_control`: reselect an existing Boss tab or relaunch the ordinary Chrome/Edge CDP session.
9. If CDP navigation to a result page closes the page or port, retry through visible UI once; if it repeats, stop and report the exact limitation.
10. A known good recovery for the search-results blocker is: launch visible Chrome/Edge with CDP, confirm `status` sees the Boss page, run `search` through the visible search box, then continue from the returned `/web/geek/jobs?...` page. In testing, Boss sometimes kept the search box text while leaving the recommendation list unchanged; the helper recovered by navigating the same visible CDP page to the equivalent query URL, kept the CDP port alive, and returned visible search results with `searchFallback`.
11. For delegated batches after login, prefer the fast-path commands before writing ad hoc CDP snippets:
    - `contacts --limit 30` to pre-filter already-contacted companies.
    - `inspect-job --company <company> --role <role>` to read finalist details and hard requirements.
    - `apply-message --company <company> --role <role> --message <text>` to click `立即沟通`, handle `继续沟通`, verify the active chat, and send the delegated message once.
    Avoid ad hoc CDP snippets unless a fast-path command is missing or returns a structured blocker.

## Post-Login Desktop Control

After the user completes login:

1. Keep using the same visible real browser window and the same authenticated session.
2. Prefer `$computer-use:computer-use` on Windows to inspect visible pages, scroll results, open job cards, read HR chats, click approved apply/chat buttons, and send approved or delegated messages.
3. If the selected window is stale, reselect the currently visible logged-in Boss browser window; ask the user to confirm when multiple plausible windows are visible.
4. Do not switch to a separate headless browser, in-memory browser, public logged-out page, mobile mirror, HTTP fetch, API shortcut, or scraped search result for logged-in actions.
5. Respect Computer Use or other tool-specific confirmation requirements for outward actions even when the skill-level delegation is active.
6. If the active control interface becomes unavailable, try another controllable visible real-browser path before manual fallback.
7. If every desktop/browser control interface becomes unavailable, state that limitation and ask whether the user wants manual fallback with pasted job text, screenshots, or takeover. Do not claim account-side actions were completed unless they were performed in the visible browser session.

## Search

1. Ask whether the user wants internship or full-time roles if this is not already confirmed.
2. Start from the user's target role and city in the same visible real browser session when logged in.
3. Apply visible filters such as salary, experience, education, company size, industry, work mode, and internship/full-time type when available.
4. Collect up to 15 jobs for the confirmed type before applying. If Boss exposes fewer than 15 result cards in the controlled page, use the actual structured count returned by the visible session and report that limit.
5. Avoid opening many chat/application flows in parallel.

## Batch Screening

For each batch:

1. Collect up to 15 visible jobs matching the confirmed job type. In the CDP helper path, use `jobs --limit 15`; it is read-only, deduplicates repeated visible cards, scrolls the current page, and returns the actual count when the page exposes fewer than 15 cards.
2. Deduplicate obvious repeated postings.
3. Score every job with `job-fit-rubric.md`.
4. Sort by score from high to low.
5. Apply only to eligible `apply` jobs in descending score order when delegated.
6. Use the current 15-job batch as the default scoring and application window unless the user sets a different cap.
7. Stop if login, CAPTCHA, identity, account security, suspicious request, or browser block appears.

## CSV Application Log

Use `scripts/boss_application_log.py` and the default `boss-applications.csv` file for restart-safe application deduplication.

1. Before every outward apply, chat-start, or opening-message action, check the CSV log before applying:
   - `python scripts/boss_application_log.py check --log boss-applications.csv --company <company> --role <role>`
2. If the command reports an existing company/role match, skip jobs already present in the CSV log after restart and report the skip in the batch summary.
3. After the browser confirms a successful application, chat start, or opening message for the job, append the company and role to the CSV log after each successful application:
   - `python scripts/boss_application_log.py add --log boss-applications.csv --company <company> --role <role> --target-type <internship|full-time> --location <city> --action <apply|start chat|send message>`
4. Do not add CSV rows for jobs that were only drafted, failed, blocked, ambiguous, skipped, or stopped by F8.
5. If the user provides a different CSV path, use that path consistently for both `check` and `add` throughout the run.

## Batch Apply Loop With Message Check

Use this sequence when the user delegates batch or bulk delivery across one or more batches:

1. Clear the stop flag before starting a new run with `python scripts/boss_stop_hotkey.py clear`. When possible, start `python scripts/boss_stop_hotkey.py listen` in a separate terminal/session and tell the user: Press F8 to stop applying.
2. Keep the authorization bounded: confirmed internship or full-time type, search filters, score threshold, per-batch apply cap, and any total cap the user provided. F8 is the normal manual stop control.
3. For each 15-job batch:
   - Check the F8 stop flag before every outward action with `python scripts/boss_stop_hotkey.py status`. If it is set, stop before clicking apply/chat/send/reply.
   - Collect, deduplicate, score, and sort visible jobs.
   - Load `boss-applications.csv`, check the CSV log before applying, and remove or mark duplicate company/role matches as `skip`.
   - Apply only eligible `apply` jobs in descending score order and within the per-batch cap.
   - Send the approved or delegated greeting and at most one post-greeting follow-up only when the active chat target still matches the selected company and role.
   - After each successful application or chat-start/opening-message send, append the company and role to the CSV log after each successful application.
   - Record every company touched so the message scan can identify relevant conversations.
4. After each completed application batch, open the message page in the same visible authenticated browser session.
5. Inspect recent conversations for the companies/jobs touched in the just-completed batch and any earlier batch in the same run.
6. For each visible HR reply:
   - Verify the active conversation target matches the company/job before drafting.
   - reply only when the answer is fully grounded in the user's resume/profile or current conversation and the user delegated routine HR conversation for that job.
   - Draft but do not send when delegation is absent.
   - Stop and ask the user for fresh approval for salary, offer terms, exact interview scheduling, private information, identity/account steps, off-platform requests, suspicious content, or facts not in the profile.
7. Check the F8 stop flag again before every HR reply send. If it is set, do not send.
8. Summarize the batch: applications sent, greetings/follow-ups sent, message page checked, HR replies found, replies sent, blocked replies, and whether the stop flag is clear.
9. Include the CSV log path and the number of skipped already-logged jobs in the summary.
10. Continue directly to the next batch without asking for another confirmation when the message page check and safe delegated replies are complete, the stop flag is clear, the same filters still apply, and the site exposes more eligible results. Keep applying batch after batch until F8 is pressed, a hard safety boundary is reached, or no more eligible results are exposed.

## Inspect One Job

Capture:

- Job title and company.
- City, salary, experience, education, work mode, and industry.
- Required skills and responsibilities.
- HR or recruiter status when visible.
- Benefits, working hours, and warning signs.
- Any uncertainty caused by hidden or truncated content.

## Outward Actions

Pause before clicking buttons such as "立即沟通", "投递", "发送", resume upload, or any equivalent outward action unless the user has delegated the exact active job/action.

Execute a browser action only after the user approves that exact action or gives a specific delegated command such as "投递5" for the active numbered candidate.

Do not treat vague commands as delegation when multiple jobs or messages are possible. Ask the user to choose the job number or company.

## Delegated Apply and Chat

When delegated authorization is active:

1. Re-check that the active job/company matches the user's command.
2. For batch delegation, re-check that the job belongs to the confirmed internship/full-time type and meets the apply threshold.
3. Check `boss-applications.csv` before applying and skip the job if the same company/role is already logged.
4. Send the prepared truthful opening message or click the approved apply/start-chat button.
5. After success, append the company and role to `boss-applications.csv`.
6. Report the action, exact message text, and CSV log update.
7. Continue routine HR replies for the same job if the user delegated ongoing conversation.
8. Stop when a boundary from `message-policy.md` is reached.
9. Perform these actions only in the same visible real browser session after login, preferably through Computer Use on Windows.
10. If Computer Use requires action-time confirmation for the UI action, ask immediately before clicking or sending.
11. Check the F8 stop flag before every outward action in a batch or bulk run.
12. If that session cannot be controlled, pause and ask for manual handoff.

Delegation never covers login, CAPTCHA, phone verification, SMS/OTP codes, identity checks, account security, payment, resume upload/change, or suspicious off-platform requests.

## Apply Additional Jobs With Follow-Up

Use this sequence when the user asks to apply to more jobs and authorizes a post-greeting follow-up:

1. Re-check the same visible authenticated Boss session before any outward action.
2. Exclude already-contacted companies from the current thread or message page.
3. Collect and score the visible result batch, then select 3 additional eligible internship jobs unless the user gives a different number.
4. For each selected job:
   - Verify the active detail pane matches the selected title and company.
   - Click `立即沟通` only for that verified job.
   - Confirm the platform greeting or prepared opening message was sent.
   - Send at most one follow-up from `message-policy.md` only when the active chat target still clearly matches the same company.
   - Detect existing follow-up messages only inside the current conversation pane. Do not use whole-page text, because the left conversation list can contain follow-ups from other companies and cause a false duplicate.
   - If Boss shows a `greet-boss` overlay, close the greet-boss dialog with `留在此页` or the safest visible close action before selecting the next result.
5. Treat message-page inspection as read-only unless the exact chat has delegated reply authorization; message-page inspection is read-only by default.
6. Stop for login, CAPTCHA, identity, account-security, payment, off-platform, salary, private-information, or ambiguous-company prompts.

## Fallbacks

- If one browser automation surface is unavailable, try the next controllable visible real-browser path before manual fallback.
- If the user verified in a browser that Codex cannot control, ask the user to verify once in the controlled visible browser session instead of asking for screenshots.
- If every real-browser control path is unavailable, ask whether the user wants manual fallback with pasted job text or screenshots.
- If the site blocks automation, ask the user to take over and continue from visible page context.
- If a page changes after approval, pause again and confirm the new visible action.
- If HR replies and no delegated conversation is active, draft a response but do not send until the user approves.
