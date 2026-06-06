# Boss Web Workflow

Use this workflow when the user wants Codex to open or guide Boss web. Respect platform boundaries and user account safety at every step.

## Browser Setup

- Open Boss web through an available browser automation capability that can show a visible, user-controllable browser for login.
- Prefer a persistent, visible browser session for login. Avoid headless or in-memory browser sessions for login because they may not share the user's authenticated state.
- After login, continue all Boss work in the same visible real browser session through `$computer-use:computer-use` on Windows when available, or another available desktop/browser control interface.
- Ask the user to complete login, QR login, phone verification, CAPTCHA, identity checks, account security, payment, or consent screens.
- Do not request, store, or paste credentials, phone numbers used for login, SMS codes, OTP codes, QR login confirmations, or backup codes.
- If the user sends a login code to Codex, do not use it. Ask the user to enter it directly in the browser and say when login is complete.
- Do not attempt to bypass anti-bot controls, rate limits, page restrictions, or platform safety prompts.

## Login Handoff

When Boss asks for login:

1. Open a visible real Boss login page in the browser session that will be used for later screening.
2. Stop before entering account identifiers or verification codes.
3. Tell the user to type the phone number, SMS code, QR confirmation, or CAPTCHA directly in the visible browser.
4. Resume in that same browser session only after the user says login is complete or the page visibly reaches the job/search experience.
5. If the current automation cannot access a visible real browser, say so and fall back to user-pasted job text instead of using a separate logged-out session.

## Computer Use Control Path

Use this path whenever Windows desktop control is available or the user explicitly asks to allow `$computer-use:computer-use`:

1. Invoke and follow `$computer-use:computer-use` before declaring desktop control unavailable.
2. Use its supported setup flow, then list apps/windows and select the existing visible browser window that contains Boss.
3. Capture the current window state with screenshot and, when useful, accessibility text.
4. Use Computer Use actions for scroll, click, type, and key input against the selected Boss browser window.
5. After each state-changing page transition, refresh the window state before relying on element indexes.
6. Do not automate Boss through PowerShell SendKeys, Windows Run, terminal UI automation, guessed window handles, or unrelated foreground scripting.
7. If Computer Use reports unavailable, stopped, or helper communication failure, report that exact limitation and fall back to screenshots, pasted job text, or manual handoff.
8. Respect Computer Use action-time confirmations. Job applications, chat starts, HR messages, uploads, sensitive-data transmission, CAPTCHA solving, and browser permissions may require confirmation even when skill-level delegation is active.

## Post-Login Desktop Control

After the user completes login:

1. Keep using the same visible real browser window and the same authenticated session.
2. Prefer `$computer-use:computer-use` on Windows to inspect visible pages, scroll results, open job cards, read HR chats, click approved apply/chat buttons, and send approved or delegated messages.
3. Do not switch to a separate headless browser, in-memory browser, public logged-out page, mobile mirror, or scraped search result for logged-in actions.
4. Respect Computer Use or other tool-specific confirmation requirements for outward actions even when the skill-level delegation is active.
5. If the desktop/browser control interface becomes unavailable, state that limitation and ask the user to paste job text, provide screenshots, or take over manually. Do not claim account-side actions were completed unless they were performed in the visible browser session.

## Search

1. Ask whether the user wants internship or full-time roles if this is not already confirmed.
2. Start from the user's target role and city in the same visible real browser session when logged in.
3. Apply visible filters such as salary, experience, education, company size, industry, work mode, and internship/full-time type when available.
4. Collect up to 50 jobs for the confirmed type before applying.
5. Avoid opening many chat/application flows in parallel.

## Batch Screening

For each batch:

1. Collect up to 50 visible jobs matching the confirmed job type.
2. Deduplicate obvious repeated postings.
3. Score every job with `job-fit-rubric.md`.
4. Sort by score from high to low.
5. Apply only to eligible `apply` jobs in descending score order when delegated.
6. Default to at most 15 applications per 50-job batch unless the user sets a different cap.
7. Stop if login, CAPTCHA, identity, account security, suspicious request, or browser block appears.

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
3. Send the prepared truthful opening message or click the approved apply/start-chat button.
4. Report the action and exact message text.
5. Continue routine HR replies for the same job if the user delegated ongoing conversation.
6. Stop when a boundary from `message-policy.md` is reached.
7. Perform these actions only in the same visible real browser session after login, preferably through Computer Use on Windows.
8. If Computer Use requires action-time confirmation for the UI action, ask immediately before clicking or sending.
9. If that session cannot be controlled, pause and ask for manual handoff.

Delegation never covers login, CAPTCHA, phone verification, SMS/OTP codes, identity checks, account security, payment, resume upload/change, or suspicious off-platform requests.

## Fallbacks

- If browser automation is unavailable, ask the user to paste job text.
- If the site blocks automation, ask the user to take over and continue from visible page context.
- If a page changes after approval, pause again and confirm the new visible action.
- If HR replies and no delegated conversation is active, draft a response but do not send until the user approves.
