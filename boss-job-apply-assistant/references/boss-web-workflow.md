# Boss Web Workflow

Use this workflow when the user wants Codex to open or guide Boss web. Respect platform boundaries and user account safety at every step.

## Browser Setup

- Open Boss web only through an available browser automation capability.
- Ask the user to complete login, QR login, phone verification, CAPTCHA, identity checks, account security, payment, or consent screens.
- Do not request, store, or paste credentials, phone numbers used for login, SMS codes, OTP codes, QR login confirmations, or backup codes.
- If the user sends a login code to Codex, do not use it. Ask the user to enter it directly in the browser and say when login is complete.
- Do not attempt to bypass anti-bot controls, rate limits, page restrictions, or platform safety prompts.

## Login Handoff

When Boss asks for login:

1. Navigate to the login page if needed.
2. Stop before entering account identifiers or verification codes.
3. Tell the user to type the phone number, SMS code, QR confirmation, or CAPTCHA directly in the browser.
4. Resume only after the user says login is complete or the page visibly reaches the job/search experience.

## Search

1. Start from the user's target role and city.
2. Apply visible filters such as salary, experience, education, company size, industry, and work mode when available.
3. Inspect one job at a time.
4. Avoid opening many chat/application flows in parallel.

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
2. Send the prepared truthful opening message or click the approved apply/start-chat button.
3. Report the action and exact message text.
4. Continue routine HR replies for the same job if the user delegated ongoing conversation.
5. Stop when a boundary from `message-policy.md` is reached.

Delegation never covers login, CAPTCHA, phone verification, SMS/OTP codes, identity checks, account security, payment, resume upload/change, or suspicious off-platform requests.

## Fallbacks

- If browser automation is unavailable, ask the user to paste job text.
- If the site blocks automation, ask the user to take over and continue from visible page context.
- If a page changes after approval, pause again and confirm the new visible action.
- If HR replies and no delegated conversation is active, draft a response but do not send until the user approves.
