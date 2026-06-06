# Boss Job Apply Assistant Design

## Goal

Create a Codex skill in this repository that helps the user use Boss web more efficiently for job search, resume-based job matching, application preparation, and HR conversation drafting.

The skill must use a semi-automated browser workflow: Codex may ask whether the user wants internship or full-time roles, open Boss web, let the user log in through a visible real browser, continue every post-login search and action in that same visible browser through `$computer-use:computer-use` on Windows when available or another desktop/browser control interface, screen 50-job batches, score and rank jobs, draft messages, and execute applications or HR messages after either per-action confirmation or bounded user delegation for a specific job or scored batch.

## Scope

The skill supports:

- Reading a user-provided resume/profile file and job preferences.
- Asking whether the user wants internship or full-time roles before searching.
- Opening Boss web in a browser-capable Codex environment when available, using a visible real browser page for user login.
- Continuing all post-login browsing, screening, applying, messaging, and HR replies in that same visible real browser through `$computer-use:computer-use` on Windows when available, or another available desktop-control or browser-control interface.
- Searching jobs by role, city, salary, experience level, company filters, and user preferences.
- Screening up to 50 jobs per batch for the confirmed job type.
- Evaluating each job against the user's resume and preferences.
- Producing a fit score, risks, missing requirements, and recommended action.
- Sorting jobs by score and applying to eligible jobs in descending score order when delegated.
- Drafting concise, truthful, personalized HR opening messages.
- Drafting follow-up replies based on HR messages.
- Pausing for user approval before any application, chat initiation, or message send unless the user has delegated that exact job/action, such as "投递5".

The skill does not support:

- Fully automatic mass applications to unspecified jobs or jobs outside the confirmed internship/full-time type.
- Switching to a separate headless, in-memory, public, logged-out, or scraped session after the user logs in.
- Using PowerShell SendKeys, Windows Run, terminal UI automation, guessed window handles, or unrelated foreground scripting as a substitute for Computer Use.
- Sending messages without either user review or bounded delegation.
- Inventing or exaggerating user experience, education, skills, salary history, identity, availability, or work authorization.
- Bypassing Boss login, anti-bot controls, rate limits, CAPTCHA, or platform restrictions.
- Requesting, receiving, storing, or entering phone/SMS/OTP verification codes for login.
- Storing Boss credentials or sensitive resume data inside the skill package.

## Architecture

Create a skill folder named `boss-job-apply-assistant` in the repository root.

The skill contains:

- `SKILL.md`: Trigger description, workflow, browser operating rules, human-confirmation/delegation gates, and output format.
- `references/job-fit-rubric.md`: Scoring rubric for resume-to-job matching.
- `references/message-policy.md`: Rules for HR communication drafts.
- `references/boss-web-workflow.md`: Browser workflow, Computer Use control path, state handling, and fallback behavior.
- `assets/profile-template.md`: A privacy-safe template the user can copy into a separate local profile file.
- `scripts/boss_cdp.py`: A visible Chrome/Edge CDP helper for the ordinary-browser fallback path when Playwright or in-app browser control loses the Boss tab, returns `about:blank`, or cannot distinguish search results from a homepage/login/security redirect.
- `agents/openai.yaml`: Human-facing metadata for Codex skill lists.

The CDP helper is only a same-session browser-control aid. It must not call Boss backend APIs, bypass login/security checks, mutate hidden app state, or replace the visible authenticated browser session after login.

## Workflow

1. Collect inputs:
   - Ask for or locate the resume/profile file.
   - Ask whether the user wants internship or full-time roles before search.
   - Ask for target roles, cities, salary range, industries, company size, work mode, and deal-breakers if missing.
   - Ask whether the user wants job discovery, message drafting, or both.

2. Prepare browser session:
   - Open Boss web only through an approved browser automation capability.
   - Prefer a visible real browser page for login so the user can authenticate directly in the same session used for screening.
   - Let the user handle login, CAPTCHA, verification, or any sensitive authentication step.
   - Never ask for or enter phone/SMS/OTP codes; the user must type them directly in the browser.
   - Never request or store Boss credentials.
   - After the user confirms login, continue in that same visible browser session using `$computer-use:computer-use` on Windows when available for search, scrolling, job inspection, applications, messages, and HR replies.
   - Follow Computer Use setup, app/window discovery, screenshot/accessibility capture, scroll, click, and text-entry rules before declaring desktop control unavailable.
   - If Computer Use and in-app/headed browser control cannot keep the Boss tab stable, use the ordinary Chrome/Edge CDP helper only against a visible browser session. Prefer `status` and visible UI `search`; if the visible search UI accepts the query but leaves the recommendation list unchanged, the helper may navigate that same visible page to the equivalent jobs query URL and report a fallback marker. Use the separate `direct` command for explicit diagnostics.
   - Do not use PowerShell SendKeys, Windows Run, terminal UI automation, guessed window handles, or unrelated foreground scripting to drive the browser.
   - If every same-session visible browser control path is unavailable, say so and ask whether the user wants pasted text, screenshots, or manual handoff rather than using a separate logged-out/headless session.

3. Search and inspect jobs:
   - Use the user's target roles and filters.
   - Operate in the same visible real browser session once logged in.
   - Screen up to 50 jobs in the confirmed internship/full-time type.
   - Capture title, company, city, salary, experience, education, job description, required skills, benefits, and HR status when visible.

4. Score fit:
   - Apply the rubric from `references/job-fit-rubric.md`.
   - Sort jobs by score from high to low.
   - Produce a short decision: apply, maybe, skip.
   - Explain the top match reasons and top concerns.

5. Draft user-approved actions:
   - For good matches, draft a tailored HR opening message.
   - For HR replies, draft a truthful response in the user's voice.
   - Before any outward action, show the exact target job/company and exact message text, then ask for explicit approval unless a specific delegated command is active.

6. Execute confirmed actions:
   - Only after the user approves or delegates the exact job/action, Codex may click apply/chat/send for that specific job and message in the same visible real browser session.
   - When using Computer Use, follow its action-time confirmation requirements even if the Boss skill has delegated authorization.
   - Under batch delegation, apply only to eligible `apply` jobs in score order, defaulting to at most 15 applications per 50-job batch unless the user sets another cap.
   - After executing, record a compact local summary in the conversation or a user-specified tracking file if requested.

## Human Confirmation And Delegation Gates

The skill must pause and ask for approval before:

- Clicking "立即沟通", "投递", "发送", or equivalent outward actions when no specific delegated command is active.
- Sending any HR message or follow-up.
- Uploading or changing a resume.
- Applying to a job that has material mismatch, such as salary below minimum, wrong city, wrong seniority, or missing must-have requirements.
- Taking any action on pages that look like payment, identity verification, account security, or consent screens.

Approval or delegation must be specific. "Continue" is not enough for multiple jobs. Commands such as "投递5" authorize only that numbered candidate if the job/company is unambiguous. Batch delegation requires confirmed job type, 50-job screening, scoring, sorting, and apply-threshold filtering.

Under delegated authorization, Codex may continue routine HR conversation for the same job, but must pause for salary negotiation, offer decisions, contract terms, identity/account steps, private information beyond the resume/profile, suspicious off-platform requests, or facts not available in the resume/profile.

Delegated authorization never covers login, SMS/OTP code entry, QR login confirmation, CAPTCHA, payment, identity verification, or account-security steps.

## Job Fit Output

For each inspected job, the skill should return:

```text
Job: <title> at <company>
Target type: internship | full-time
Decision: apply | maybe | skip
Fit score: <0-100>
Why it matches: <2-4 bullets>
Concerns: <0-3 bullets>
Suggested message: <short HR message>
Needs confirmation: yes, before sending
```

For a 50-job batch, the skill should return a sorted ranking table with score, decision, company, role, key reason, and risk. Only `apply` jobs above threshold can be sent under delegated batch mode.

## Error Handling

- If Boss blocks automation, ask the user to take over manually and continue from visible page context when possible.
- If Computer Use reports unavailable, stopped, or helper communication failure, state that limitation and switch to pasted job text, screenshots, or manual handoff. Do not claim logged-in actions were completed.
- If another desktop/browser control interface cannot access the logged-in visible browser, state the limitation and switch to pasted job text, screenshots, or manual handoff. Do not claim logged-in actions were completed.
- If login or CAPTCHA appears, stop and ask the user to complete it.
- If the user sends a login verification code to Codex, do not use it; ask the user to enter it directly in the browser.
- If job details are ambiguous, mark uncertainty rather than guessing.
- If the resume lacks required information, ask the user before filling gaps.
- If browser automation is unavailable, fall back to manual copy-paste workflow: the user provides job text, Codex scores and drafts messages.

## Testing Strategy

Validate the skill without sending real applications:

- Run the skill validator for frontmatter and naming.
- Compile and run the CDP helper tests without starting a real Boss application flow.
- Verify the helper returns structured JSON for unavailable CDP ports; classifies homepage, results, login, security check, and lost-control states; and recovers when visible UI search does not retain the query.
- Forward-test against pasted sample job descriptions.
- Simulate browser workflow using a mock page or manual copy-paste content.
- Check that every outward action includes a confirmation gate.
- Check that message drafts do not invent facts or overclaim experience.

## Open Decisions

The CDP helper is included for repeated ordinary Chrome/Edge recovery steps, but it remains subordinate to `$computer-use:computer-use` and other same-session visible browser control paths. Real Boss login, CAPTCHA, identity/security checks, applications, and message sends still require the visible browser workflow and the user-approval/delegation gates above.

The first version will not create a real resume file. It will include only a privacy-safe template and instruct the user to store real resume/profile data outside the skill package.
