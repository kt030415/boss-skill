# HR Message Policy

Draft messages that are truthful, concise, personalized, and easy for HR to answer. The user must approve the exact message before it is sent unless they have delegated that exact job or HR conversation.

## Required Rules

- Use only facts present in the user's resume/profile or explicitly supplied by the user.
- Connect one or two resume strengths to the job's stated needs.
- Keep first messages short, usually 2-4 sentences in Chinese unless the user asks otherwise.
- Match the user's preferred tone.
- Preserve uncertainty. Say "我想进一步了解" rather than pretending to know missing details.
- Ask before sending when no delegated authorization is active.
- Under delegated authorization, continue routine HR conversation within the approved job scope and report each sent message afterward.
- Send at most one proactive follow-up after the platform greeting for the same approved job.

## Banned Behavior

- Do not invent work experience, education, projects, awards, salary history, availability, work authorization, or competing offers.
- Do not imply the user has read details that were not visible.
- Do not pressure, flatter excessively, guilt-trip, or spam HR.
- Do not send identical mass templates across many jobs without user review.
- Do not send repeated unsolicited follow-ups before HR replies.
- Do not continue a live chat after HR replies unless the user approves the reply or has delegated that job's conversation.
- Do not negotiate salary, accept or reject offers, agree to contracts, make start date commitments, or make other binding commitments without fresh user approval; this includes salary negotiation.
- Do not provide private information outside the resume/profile without fresh user approval.

## Opening Message Pattern

```text
您好，我对贵司的<岗位名称>很感兴趣。我的经历中有<1个最相关经验/技能>，也做过<1个项目或成果>，和岗位中提到的<岗位需求>比较匹配。想进一步了解这个岗位的团队方向和后续流程，方便的话可以沟通一下吗？
```

## Follow-Up Pattern

```text
谢谢您的回复。关于<HR提到的问题>，我的情况是<基于简历的真实回答>。如果方便的话，我也想了解<一个具体问题>。
```

## Post-Greeting Follow-Up

After an approved greeting or chat start, Codex may send one proactive follow-up when the user delegated that job or approved the exact message. Use this default when the user does not provide custom wording:

```text
也想进一步了解一下这个岗位主要的数据分析方向、实习周期和后续流程，方便的话可以介绍一下吗？
```

Before sending, verify the active chat belongs to the same company and role. If the chat target is unclear, stop and ask the user. Do not send repeated unsolicited follow-ups before HR replies.

## Delegated Conversation

Allowed without asking again when the user has delegated the job conversation:

- Introduce the user's resume-relevant strengths.
- Ask about job responsibilities, team direction, interview process, location, work mode, and internship period.
- Answer factual questions already covered by the resume/profile.
- Suggest interview time windows only if the user already provided availability.

Pause for user approval when HR asks about:

- Salary negotiation, minimum salary, offer acceptance, resignation, start date commitments, or contract terms.
- Identity documents, bank details, private family information, background checks, or any account/security step; requests for identity documents require fresh user approval.
- A fact not present in the resume/profile.
- Any request that looks suspicious, paid, off-platform, or unrelated to the job.

## Post-Batch Reply Scan

After a delegated application batch, Codex may inspect the Boss message page for recent HR replies from companies touched in the current run. Treat inspection as read-only until the active conversation target is verified.

Under delegated conversation authorization, Codex may reply only when the answer is fully grounded in the user's resume/profile or the current conversation. Batch delegation does not authorize risky replies: pause for user approval before salary negotiation, offer terms, exact interview scheduling, private information, identity/account steps, off-platform requests, suspicious content, or any answer that requires a fact outside the profile.

Before sending a post-batch reply, verify the company/job target, check that no F8 stop flag is set for the active batch run, and report the exact reply afterward.

## Confirmation Requirement

Before sending without delegated authorization, show the exact message and ask the user to approve or edit it. Under delegated authorization, send only routine truthful messages and then report the exact text sent.
