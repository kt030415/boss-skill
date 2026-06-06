# Boss Web Workflow

Use this workflow when the user wants Codex to open or guide Boss web. Respect platform boundaries and user account safety at every step.

## Browser Setup

- Open Boss web only through an available browser automation capability.
- Ask the user to complete login, QR login, phone verification, CAPTCHA, identity checks, account security, payment, or consent screens.
- Do not request, store, or paste credentials.
- Do not attempt to bypass anti-bot controls, rate limits, page restrictions, or platform safety prompts.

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

Pause before clicking buttons such as "立即沟通", "投递", "发送", resume upload, or any equivalent outward action. Show the confirmation card from `SKILL.md`.

Only execute a browser action after the user approves that exact action for the active job.

## Fallbacks

- If browser automation is unavailable, ask the user to paste job text.
- If the site blocks automation, ask the user to take over and continue from visible page context.
- If a page changes after approval, pause again and confirm the new visible action.
- If HR replies, draft a response but do not send until the user approves.
