# Boss Web Workflow

Use this workflow when the user wants Codex to open or guide Boss web. Respect platform boundaries and user account safety at every step.

## Browser Setup

- Open Boss web through an available browser automation capability that can show a visible, user-controllable browser for login.
- Prefer a persistent, visible browser session for login. Avoid headless or in-memory browser sessions for login because they may not share the user's authenticated state.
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

## Search

1. Ask whether the user wants internship or full-time roles if this is not already confirmed.
2. Start from the user's target role and city.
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

Delegation never covers login, CAPTCHA, phone verification, SMS/OTP codes, identity checks, account security, payment, resume upload/change, or suspicious off-platform requests.

## Fallbacks

- If browser automation is unavailable, ask the user to paste job text.
- If the site blocks automation, ask the user to take over and continue from visible page context.
- If a page changes after approval, pause again and confirm the new visible action.
- If HR replies and no delegated conversation is active, draft a response but do not send until the user approves.
