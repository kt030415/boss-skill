---
name: boss-job-apply-assistant
description: Semi-automated Boss web job application assistant for resume-based job search, job fit scoring, application preparation, direct user-authorized applications, and HR conversation drafting. Use when Codex needs to open or guide Boss web workflows, inspect job postings, compare jobs to a user resume/profile, draft truthful personalized HR messages, track application decisions, or help the user apply and chat on Boss with either per-action approval or a bounded delegated authorization from the user.
---

# Boss Job Apply Assistant

## Operating Boundary

Use this skill to help the user search Boss web, compare jobs to their resume, draft HR messages, prepare applications, and execute user-authorized applications. Keep the workflow semi-automated by default: inspect and draft freely, then either pause for approval or proceed under a bounded delegated authorization.

Never upload or change resumes, edit account data, bypass verification, request or enter phone/SMS/OTP codes, handle payment/identity screens, or invent user facts. Let the user handle login, phone verification, CAPTCHA, identity checks, payment prompts, consent screens, and account-security steps directly in the browser.

## Inputs

Ask for missing inputs only when needed:

- Resume/profile file path or pasted resume text.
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

Delegated authorization is bounded to the specific job/company or explicitly listed candidates. It does not permit bulk applications to unspecified jobs, credential handling, phone/SMS/OTP code handling, identity verification, resume uploads, account changes, or promises beyond the user's profile.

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

## Workflow

1. Build the search context.
   - Summarize the user's profile in 3-5 factual bullets.
   - List target filters and hard deal-breakers.
   - Ask one concise question if a required filter is missing and guessing would cause bad applications.

2. Open or continue Boss web.
   - Use an available browser automation capability when appropriate.
   - Stop for user login, CAPTCHA, phone verification, QR code login, SMS/OTP code entry, or account security.
   - If the user sends a login code to Codex, do not use it; ask the user to type it directly into the browser.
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

6. Decide whether approval is already delegated.
   - Show the exact job/company, intended action, and exact message.
   - If the user just gave a specific delegated command, proceed for that one job/action.
   - If no delegated authorization is active, ask the user to approve that one action.
   - Treat broad replies like "continue" as approval only when there is exactly one visible action and the exact message/action has just been shown.

7. Execute only the approved action.
   - After approval or delegated authorization, click or send only the approved item.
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

## Tracking

If the user asks to track applications, append a compact table in the conversation or a user-specified file:

```text
Date | Company | Role | Decision | Action taken | Message sent | Follow-up needed | Notes
```

Do not create or update tracking files unless the user requests it or provides a path. Always summarize actions taken under delegated authorization in the conversation.
