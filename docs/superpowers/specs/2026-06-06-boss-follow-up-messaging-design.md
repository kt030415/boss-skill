# Boss Follow-Up Messaging Design

## Goal

Extend `boss-job-apply-assistant` so it can handle a post-greeting Boss workflow: after an approved application or chat-start sends the platform greeting, Codex may send one short, truthful follow-up question, then read HR replies and continue only within safe, resume-grounded boundaries.

The immediate live-work target is to apply to 3 additional eligible data-analysis internship roles in the same visible logged-in Boss session, using the same screening and safety rules.

## Scope

The update supports:

- Sending at most one proactive follow-up after a greeting for an approved or delegated job.
- Using a concise default follow-up when the user does not supply one:

```text
也想进一步了解一下这个岗位主要的数据分析方向、实习周期和后续流程，方便的话可以介绍一下吗？
```

- Reading HR replies in the same visible authenticated Boss session.
- Drafting and, under delegated conversation authorization, sending routine replies only when the answer is fully grounded in the user's profile or current chat.
- Asking routine job questions about responsibilities, team direction, work location, internship period, interview process, and next steps.
- Applying to 3 additional eligible internship jobs after screening and deduping already-contacted companies.

The update does not support:

- Repeated unsolicited follow-ups to the same HR.
- Sending facts not present in the user's profile or visible chat.
- Salary negotiation, offer acceptance/rejection, exact start-date commitments, contract terms, identity documents, bank details, CAPTCHA, login, security verification, payment, or off-platform requests.
- Treating a generic "continue" as permission to send unlimited messages across unrelated chats.

## Approach Options

### Recommended: Policy-First Workflow Update

Add a compact "post-greeting follow-up" section to `SKILL.md`, a detailed policy section to `references/message-policy.md`, and browser execution steps to `references/boss-web-workflow.md`. Keep scripts focused on browser state and job extraction; do not add message-sending helpers unless repeated failures show a deterministic need.

This is best because the new behavior is mainly policy and workflow, not parsing.

### Scripted Follow-Up Helper

Add a CDP command that locates the chat input and sends the follow-up. This would reduce manual browser-control code but increases the risk of automating message transmission too opaquely. It also makes live-site selectors part of the core skill.

### Conversation Ledger

Add a local tracking file for every application and HR reply. This is useful for long campaigns, but the current user did not ask to persist tracking files. It can be added later when explicitly requested.

## Chosen Design

Use the policy-first update.

`SKILL.md` will gain:

- A short trigger phrase in the description for post-greeting follow-up and HR reply handling.
- Delegated authorization language that distinguishes one follow-up per approved job from ongoing routine chat.
- Workflow steps after application: verify send result, optionally send the one follow-up, monitor/read replies, and stop at safety boundaries.

`references/message-policy.md` will gain:

- Default follow-up text.
- A "one proactive follow-up" rule.
- Allowed reply categories.
- Mandatory stop categories.
- Reporting format for messages sent after the initial greeting.

`references/boss-web-workflow.md` will gain:

- A live execution sequence for applying additional jobs: collect, filter out already-contacted companies, select 3 eligible jobs, send greeting, close overlays, send one follow-up when authorized, and read replies.
- A rule that message-page inspection is read-only unless the exact chat is authorized for a reply.

No new script is required for this revision.

## Live Boss Execution Plan

After the skill update is validated:

1. Re-check the same visible logged-in Boss session.
2. Read the current job results or rerun the current search if needed.
3. Exclude companies already contacted in this thread: Shopee, 得物App, bilibili, 百观科技, 长城汽车.
4. Select 3 additional eligible data-analysis internship roles using the existing rubric.
5. For each selected role:
   - Verify the active detail pane matches the selected company and title.
   - Click `立即沟通` only for that selected job.
   - Confirm the greeting was sent or visible in the message list.
   - Send the one default follow-up only if the chat input is clearly for that same company.
   - Close any Boss overlay before moving to the next job.
6. Inspect replies only in read-only mode first.
7. Reply under delegation only to routine questions answerable from the known profile. Stop for anything outside the allowed categories.

## Testing Strategy

Validation must include:

- `quick_validate.py` on the skill folder.
- Existing unit tests for `boss_cdp.py`.
- A text scan confirming the new policy mentions one proactive follow-up, default follow-up text, and stop conditions.
- Live Boss read-only status check before any additional outward action.

If a browser action or test fails, use systematic debugging before changing implementation or retrying the live flow.
