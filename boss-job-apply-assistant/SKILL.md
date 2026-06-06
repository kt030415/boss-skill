---
name: boss-job-apply-assistant
description: Semi-automated Boss web job application assistant for resume-based job search, job fit scoring, application preparation, and HR conversation drafting. Use when Codex needs to open or guide Boss web workflows, inspect job postings, compare jobs to a user resume/profile, draft truthful personalized HR messages, track application decisions, or help the user apply to jobs with explicit user approval before every outward action such as clicking apply, starting chat, sending messages, uploading resumes, or continuing HR conversations.
---

# Boss Job Apply Assistant

## Operating Boundary

Use this skill to help the user search Boss web, compare jobs to their resume, draft HR messages, and prepare applications. Keep the workflow semi-automated: inspect and draft freely, but pause before every outward action.

Never send, apply, start chat, upload a resume, edit account data, bypass verification, or continue a live HR conversation without explicit approval for the exact job and exact message/action. Let the user handle login, CAPTCHA, identity checks, payment prompts, consent screens, and account-security steps.

## Inputs

Ask for missing inputs only when needed:

- Resume/profile file path or pasted resume text.
- Target roles, cities, salary range, seniority, industries, company size, work mode, and deal-breakers.
- Preferred communication tone, such as concise, enthusiastic, formal, or direct.
- Whether the task is job discovery, fit scoring, HR message drafting, follow-up drafting, or confirmed browser execution.

If the user has no profile file yet, point them to `assets/profile-template.md` and ask them to keep real private data outside the skill folder.

## References

Load only the reference needed for the current step:

- Read `references/job-fit-rubric.md` when scoring a job or deciding apply/maybe/skip.
- Read `references/message-policy.md` before drafting HR openings or replies.
- Read `references/boss-web-workflow.md` when opening Boss web, navigating search results, or executing a confirmed action.

## Workflow

1. Build the search context.
   - Summarize the user's profile in 3-5 factual bullets.
   - List target filters and hard deal-breakers.
   - Ask one concise question if a required filter is missing and guessing would cause bad applications.

2. Open or continue Boss web.
   - Use an available browser automation capability when appropriate.
   - Stop for user login, CAPTCHA, phone verification, QR code login, or account security.
   - If browser automation is unavailable or blocked, ask the user to paste the job text.

3. Inspect jobs one at a time.
   - Capture title, company, city, salary, seniority, education, required skills, description, benefits, HR status, and visible warning signs.
   - Do not queue multiple outward actions. Keep one job as the active candidate.

4. Score fit and recommend an action.
   - Use the job-fit rubric.
   - Mark uncertainty instead of filling gaps from imagination.
   - Recommend `apply`, `maybe`, or `skip`.

5. Draft the HR message.
   - Use the message policy.
   - Make the message short, truthful, and specific to the job.
   - Never invent credentials, project outcomes, degree status, salary history, work authorization, availability, or competing offers.

6. Ask for explicit confirmation.
   - Show the exact job/company, intended action, and exact message.
   - Ask the user to approve that one action.
   - Treat broad replies like "continue" as approval only when there is exactly one visible action and the exact message/action has just been shown.

7. Execute only the approved action.
   - After approval, click or send only the approved item.
   - Report what was done and note any uncertainty or site response.

## Confirmation Card

Before any outward action, show:

```text
Confirmation needed
Job: <title> at <company>
Action: <apply | start chat | send message | upload resume | reply>
Message/action text: <exact text or exact browser action>
Why this job: <1-3 short reasons>
Risks: <mismatches, uncertainty, or "none obvious">
Approve this one action? Reply yes to proceed, or edit the message.
```

## Job Review Output

Use this compact format for each inspected job:

```text
Job: <title> at <company>
Decision: apply | maybe | skip
Fit score: <0-100>
Why it matches:
- <reason>
- <reason>
Concerns:
- <concern or "none obvious">
Suggested HR message: <message>
Needs confirmation: yes, before any outward action
```

## Tracking

If the user asks to track applications, append a compact table in the conversation or a user-specified file:

```text
Date | Company | Role | Decision | Action taken | Message sent | Follow-up needed | Notes
```

Do not create or update tracking files unless the user requests it or provides a path.
