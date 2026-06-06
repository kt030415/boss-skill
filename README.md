# Boss 求职投递助手

一个用于 Boss 直聘网页求职流程的 Codex Skill，支持半自动岗位搜索、简历匹配评分、批量筛选投递、安全 HR 沟通和可中断的多批次投递循环。

本仓库打包了一个本地 skill：`boss-job-apply-assistant`。它的目标不是做一个脱离用户控制的全自动投递机器人，而是在真实可见的 Boss 浏览器会话中，帮助用户更快、更稳地完成岗位筛选、匹配判断、消息草拟和授权后的投递操作。登录、验证码、短信、身份验证等账号安全步骤始终由用户本人在可见浏览器中完成。

## 功能概览

`boss-job-apply-assistant` 可以辅助 Codex 完成一套有边界、有记录、可恢复的 Boss 求职流程：

- 在搜索前确认目标类型：实习或全职。
- 根据用户简历/profile、目标岗位、城市、薪资、年限、工作方式和硬性排除项建立搜索上下文。
- 首次打开 Boss 登录页时，只使用内置 CDP 启动脚本：`scripts/boss_cdp.py launch`。
- 将登录、CAPTCHA、二维码、手机号验证、短信/OTP、身份验证、支付、授权和账号安全步骤交给用户本人在可见浏览器中处理。
- 登录完成后，只在同一个可见、已认证的 Boss 浏览器会话中继续后续操作。
- 每批最多读取 15 个可见岗位卡片，进行筛选和排序。
- 按本地岗位匹配评分规则为岗位打分，并标记为 `apply`、`maybe` 或 `skip`。
- 草拟简短、真实、基于简历事实的 HR 沟通消息。
- 在用户批准或明确授权后，按评分从高到低执行投递、开聊或发送消息。
- 使用 `boss-applications.csv` 记录已投递公司和岗位，重启后自动跳过重复投递。
- 每个授权批次结束后检查 Boss 消息页，查看本轮触达公司的 HR 回复。
- 只在安全、常规、已授权且能由简历/profile 支撑的情况下回复 HR。
- 在同一授权范围下持续处理下一批岗位，直到用户按 F8、结果耗尽或触及安全边界。

## 安全边界

这个 skill 的核心设计是“能帮忙，但不越界”。它可以阅读页面、评分、草拟消息，并执行已批准或已授权的动作，但不能接管账号安全、身份验证或简历真实性。

它不会，也不应该：

- 输入或索要手机号、短信验证码、OTP、二维码确认、备份码、CAPTCHA 答案或身份验证信息。
- 上传、替换或修改简历。
- 修改账号设置，处理支付、安全、身份或授权页面。
- 绕过 Boss 的反爬、风控、页面限制或平台安全提示。
- 使用隐藏后端 API、未登录公开抓取、移动端镜像、无头浏览器或脱离用户登录态的会话来执行账号内操作。
- 编造工作经历、教育背景、项目成果、证书、薪资历史、到岗时间、身份资质或 offer 情况。
- 未经新授权就进行薪资谈判、接受/拒绝 offer、承诺合同条款或确定面试时间。
- 未经新授权就提供简历/profile 之外的隐私信息。

登录后，所有账号内操作都必须发生在同一个可见真实浏览器会话中。如果无法控制该会话，skill 应停止并说明限制，而不是切换到另一个未登录、隐藏或模拟的会话继续声称已操作。

## 使用流程

1. 准备本地 profile 或简历摘要。
2. 告诉 Codex 目标是实习还是全职。
3. 提供目标岗位、城市、薪资底线、年限、公司类型、工作方式和硬性排除项。
4. Codex 使用 `boss_cdp.py launch` 打开可见 Chrome/Edge Boss 登录页。
5. 用户本人在可见浏览器中完成登录和所有验证步骤。
6. Codex 在同一个已登录浏览器会话中继续。
7. Codex 读取最多 15 个符合目标类型的可见岗位。
8. Codex 检查 CSV 投递记录、为岗位打分、排序，并给出 `apply`、`maybe` 或 `skip` 建议。
9. 如果用户批准某个岗位，或授权一个有边界的批次，Codex 只对符合条件的 `apply` 岗位按评分顺序执行操作。
10. 每次成功投递、开聊或发送开场消息后，Codex 将公司和岗位写入 `boss-applications.csv`。
11. 每批结束后，Codex 检查本轮触达公司的 HR 回复，并只发送安全的授权回复。
12. 如果用户给了开放式批量授权且未按 F8，Codex 会继续进入下一批 15 个岗位。

## 授权投递规则

skill 支持“委托授权”，但授权必须清晰、可验证、范围有限。

例如 `apply job 5`、`apply this job`、`continue this HR chat for me`、`投递第 5 个`、`继续这个岗位的沟通`，都可以授权一个明确的岗位或聊天。

更宽泛的批量授权只在以下边界都明确时成立：

- 已确认目标类型：实习或全职。
- 搜索条件和硬性排除项明确。
- 评分阈值和默认决策规则明确。
- 单批或总投递上限明确，或使用默认 15 岗位批次。
- 仍在同一个可见、已登录 Boss 浏览器会话中。
- F8 停止标记未被触发。

授权永远不包括登录、安全验证、身份验证、简历上传、账号修改、薪资谈判、offer 决策、可疑站外沟通，或任何 profile 中没有事实依据的回答。

## 岗位匹配评分

岗位评分规则位于 `boss-job-apply-assistant/references/job-fit-rubric.md`。

总分 100 分：

- 岗位类型匹配：15 分。
- 岗位方向匹配：15 分。
- 必需技能匹配：20 分。
- 简历证据：15 分。
- 经验和年限匹配：10 分。
- 地点和工作方式：8 分。
- 薪资和约束条件：7 分。
- 行业和成长方向：5 分。
- 岗位信息质量：5 分。

决策规则：

- `apply`：78-100 分，且没有硬性排除项。
- `maybe`：65-77 分，或岗位有明显潜力但存在可接受差距。
- `skip`：低于 65 分，存在硬性排除项，岗位可疑，或与用户偏好冲突。

硬性排除项包括目标类型不符、薪资明显低于底线、城市或工作方式不接受、年限严重不匹配、要求用户不具备的核心资质、收费/押金/培训付费、过早索要站外隐私信息等。

## HR 消息策略

HR 消息策略位于 `boss-job-apply-assistant/references/message-policy.md`。

消息应当：

- 只基于用户简历/profile 或用户明确提供的事实。
- 首次沟通通常保持 2-4 句中文，除非用户要求其他语言或风格。
- 和可见岗位要求有具体关联。
- 礼貌、简洁，方便 HR 回复。
- 对未知信息保持不确定，不假装知道页面没有展示的细节。

默认开场消息模板：

```text
您好，我对贵司的<岗位名称>很感兴趣。我的经历中有<1个最相关经验/技能>，也做过<1个项目或成果>，和岗位中提到的<岗位需求>比较匹配。想进一步了解这个岗位的团队方向和后续流程，方便的话可以沟通一下吗？
```

在已批准或已委托的开聊后，skill 最多可以为同一个岗位主动发送一次跟进：

```text
也想进一步了解一下这个岗位主要的数据分析方向、实习周期和后续流程，方便的话可以介绍一下吗？
```

遇到重复跟进、薪资谈判、offer 条款、精确面试时间、隐私信息、身份/账号步骤、可疑请求，或任何 profile 中没有事实依据的问题时，必须暂停并请求用户确认。

## 浏览器控制设计

首次打开 Boss 登录页的路径被刻意收窄：

```powershell
python boss-job-apply-assistant/scripts/boss_cdp.py launch --port 9333 --url https://www.zhipin.com/web/user/?ka=header-login
```

在登录页打开之前，skill 不应使用 Computer Use、Playwright、Codex in-app Browser、窗口发现、截图或应用列表。这可以让登录交接更稳定：只打开一个本地可见 Chrome/Edge 页面，然后让用户直接完成账号安全步骤。

登录后，skill 优先继续控制同一个可见、已认证的浏览器会话，控制路径顺序为：

1. Windows 上可用时优先使用 `$computer-use:computer-use`。
2. 如果 Codex in-app Browser 能控制同一个可见已登录标签页，也可以使用。
3. 必要时使用有界面的持久 Playwright/CLI 浏览器会话。
4. 使用普通 Chrome/Edge CDP 会话和 `boss_cdp.py`。

登录后的账号内操作不应切换到无头浏览器、内存会话、未登录抓取、HTTP 捷径、API 调用或移动端镜像。

## 脚本说明

### `boss_cdp.py`

通过本地 DevTools/CDP 端口控制可见 Chrome 或 Edge Boss 会话。它输出 JSON，可用于浏览器启动、页面状态判断、可见 UI 搜索、岗位卡片读取、近期联系人读取、单个岗位检查和委托消息发送。

常用命令：

```powershell
python boss-job-apply-assistant/scripts/boss_cdp.py launch --port 9333
python boss-job-apply-assistant/scripts/boss_cdp.py launch --port 9333 --url https://www.zhipin.com/web/user/?ka=header-login
python boss-job-apply-assistant/scripts/boss_cdp.py status --port 9333 --query 数据分析实习
python boss-job-apply-assistant/scripts/boss_cdp.py search 数据分析实习 --port 9333
python boss-job-apply-assistant/scripts/boss_cdp.py jobs --port 9333 --limit 15
python boss-job-apply-assistant/scripts/boss_cdp.py contacts --port 9333 --limit 30
python boss-job-apply-assistant/scripts/boss_cdp.py inspect-job --port 9333 --company <company> --role <role>
python boss-job-apply-assistant/scripts/boss_cdp.py apply-message --port 9333 --company <company> --role <role> --message <text>
```

该 helper 会将页面状态分类为 `results`、`homepage`、`homepage_redirect`、`login_required`、`security_check`、`lost_control` 等。它依赖可见页面文本和选择器，不是后端 API 客户端。

`apply-message` 是单个明确岗位的委托 fast path：检查可见岗位卡片，点击可用的 `立即沟通`，必要时处理 `继续沟通`，确认当前聊天目标包含预期公司名，然后插入并发送一次委托消息。

### `boss_application_log.py`

维护 `boss-applications.csv`，用于重启后安全去重。

投递前检查：

```powershell
python boss-job-apply-assistant/scripts/boss_application_log.py check --log boss-applications.csv --company <company> --role <role>
```

确认成功投递、开聊或发送开场消息后追加记录：

```powershell
python boss-job-apply-assistant/scripts/boss_application_log.py add --log boss-applications.csv --company <company> --role <role> --target-type internship --location 上海 --action apply
```

CSV 字段包括：

- `timestamp`
- `company`
- `role`
- `target_type`
- `location`
- `action`
- `notes`
- `dedupe_key`

失败、阻塞、目标不明确、跳过、仅草稿或 F8 停止的动作不会写入 CSV。

### `boss_stop_hotkey.py`

为委托批量投递提供 F8 停止控制。默认停止标记文件为 `C:\tmp\boss-apply-stop.flag`。

```powershell
python boss-job-apply-assistant/scripts/boss_stop_hotkey.py clear
python boss-job-apply-assistant/scripts/boss_stop_hotkey.py status
python boss-job-apply-assistant/scripts/boss_stop_hotkey.py listen
```

`listen` 会等待用户按下 F8，并创建停止标记。skill 在每个向外动作前，包括投递、开聊、发送消息、回复 HR，以及每批之间，都应检查该标记。如果 F8 已触发，就不再发送任何新的投递或消息。

`listen` 需要 Python 包 `keyboard`。如果没有安装，也可以使用 `clear` 和 `status` 配合手动管理停止标记。

## Profile 模板

仓库提供了一个 profile 模板：`boss-job-apply-assistant/assets/profile-template.md`。

建议复制到自己的本地路径后填写，不要把真实隐私信息放进 skill 包本身。常用字段包括：

- 基本信息和教育背景。
- 目标城市、岗位、薪资、工作方式和年限偏好。
- 技术技能、领域知识、工具、证书。
- 项目经历和可证明成果。
- 硬性排除项。
- 希望使用的 HR 沟通语气。

## 仓库结构

```text
boss-skill/
├── boss-job-apply-assistant/
│   ├── SKILL.md
│   ├── agents/
│   │   └── openai.yaml
│   ├── assets/
│   │   └── profile-template.md
│   ├── references/
│   │   ├── boss-web-workflow.md
│   │   ├── job-fit-rubric.md
│   │   └── message-policy.md
│   └── scripts/
│       ├── boss_application_log.py
│       ├── boss_cdp.py
│       └── boss_stop_hotkey.py
├── docs/
│   └── superpowers/
│       ├── plans/
│       └── specs/
├── tests/
│   ├── test_boss_application_log.py
│   ├── test_boss_cdp.py
│   ├── test_boss_skill_policy.py
│   └── test_boss_stop_hotkey.py
├── .gitignore
└── README.md
```

## 主要文件

`boss-job-apply-assistant/SKILL.md` 是主说明文件，定义运行边界、所需输入、委托授权模型、工作流、确认卡片、批次输出格式、消息检查输出和投递追踪规则。

`boss-job-apply-assistant/agents/openai.yaml` 提供 OpenAI 接口元数据和默认 prompt，用于以预期的浏览器控制和批量投递行为激活该 skill。

`references/` 目录保存按需加载的策略文档：

- `boss-web-workflow.md`：可见浏览器会话、登录交接、CDP、Computer Use、搜索、批量筛选、CSV 记录、消息检查和 fallback。
- `job-fit-rubric.md`：评分规则、扣分项、决策阈值和硬性排除项。
- `message-policy.md`：真实 HR 消息草拟、跟进规则、委托对话规则和确认要求。

## 测试

在仓库根目录运行完整测试：

```powershell
python -m unittest discover tests
```

也可以运行单项测试：

```powershell
python -m unittest tests.test_boss_skill_policy
python -m unittest tests.test_boss_cdp
python -m unittest tests.test_boss_application_log
python -m unittest tests.test_boss_stop_hotkey
```

测试覆盖策略文本约束、CDP 页面分类和 helper 行为、CSV 去重、F8 停止标记等内容。

## 运行说明

- 默认投递日志 `boss-applications.csv` 被 Git 忽略，因为它是本地运行状态。
- CDP 浏览器 profile，例如 `.boss-cdp-profile-*/`，被 Git 忽略，因为它们是本地浏览器数据。
- `.playwright-cli/`、Python 字节码和缓存目录也被忽略。
- `boss_cdp.py` 默认 CDP profile 路径是 `C:\tmp\boss-cdp-profile`。
- 默认 CDP 端口是 `9333`。
- 默认 Boss 可见首页 URL 是 `https://www.zhipin.com/shanghai/?seoRefer=index`。

## Codex 使用示例

```text
Use $boss-job-apply-assistant. 我想找上海的数据分析实习。我的本地 profile 在 C:\Users\me\job-profile.md。避开无薪实习、培训公司、每周要求超过 5 天的岗位。先筛选 15 个岗位，打分并展示排名，投递前让我确认。
```

委托批量投递示例：

```text
Use $boss-job-apply-assistant. 只投实习。对评分 78 分以上的岗位按 15 个一批进行投递，开场问候后发送默认跟进，每批结束检查 HR 回复，然后继续下一批，直到我按 F8。
```

即使用户给了批量授权，Codex 仍应在登录/安全验证、岗位目标不明确、不安全 HR 回复、薪资/offer 承诺、隐私信息、浏览器控制丢失或其他硬边界处停止。

## 当前定位

这个 skill 面向本地辅助使用，尤其适合 Windows、可见 Chrome/Edge 浏览器和登录后可用 Computer Use 的场景。它不是完全自主的投递机器人，不是凭据处理器，也不是平台绕过工具。它的目标是：在用户能看见、能打断、能授权的前提下，把重复、耗时、容易漏记录的求职流程做得更快、更稳。

---

# English Version

# Boss Job Apply Assistant

A Codex skill for semi-automated Boss web job discovery, fit scoring, batch application, and safe HR messaging.

This repository packages a local skill named `boss-job-apply-assistant`. It is designed for users who want Codex to help with Boss job search workflows while keeping account security, resume truthfulness, and user approval boundaries explicit. The skill opens Boss in a visible browser, lets the user complete login and verification directly, then continues in the same authenticated browser session for search, screening, scoring, approved application actions, and routine delegated HR replies.

## What It Does

`boss-job-apply-assistant` helps Codex perform a bounded, resume-grounded Boss application workflow:

- Ask whether the target is internship or full-time before searching.
- Build a search context from the user's resume/profile, target roles, city, salary range, seniority, work mode, and deal-breakers.
- Open the initial Boss login page with the bundled CDP helper only: `scripts/boss_cdp.py launch`.
- Hand all login, CAPTCHA, QR, phone verification, SMS/OTP, identity, payment, consent, and account-security steps to the user in the visible browser.
- Continue after login only in the same visible authenticated browser session.
- Collect and screen jobs in batches of up to 15 visible result cards.
- Score jobs against the local fit rubric and classify each as `apply`, `maybe`, or `skip`.
- Draft short, truthful, resume-grounded HR messages.
- Execute approved or delegated apply/chat/message actions in score order.
- Keep a CSV application log so restarts can skip already-applied company/role pairs.
- Check the Boss message page after each delegated batch for HR replies from jobs touched in the run.
- Send only safe, routine, delegated HR replies that are grounded in the resume/profile or current conversation.
- Continue batch after batch under the same bounded authorization until F8 is pressed, results are exhausted, or a safety boundary is reached.

## Safety Model

The skill is intentionally conservative. It can inspect, score, draft, and execute approved actions, but it must not cross account, identity, or truthfulness boundaries.

It must not:

- Enter or request phone numbers, SMS codes, OTP codes, QR confirmations, backup codes, CAPTCHA answers, or identity verification data.
- Upload, replace, or edit resumes.
- Change account settings or handle payment/security screens.
- Bypass Boss anti-bot controls, rate limits, page restrictions, or platform safety prompts.
- Use hidden backend APIs, public logged-out scraping, mobile mirrors, or headless sessions for logged-in account actions.
- Invent experience, education, projects, awards, salary history, availability, authorization status, or competing offers.
- Negotiate salary, accept/reject offers, agree to contracts, or commit to exact interview times without fresh approval.
- Send private information outside the resume/profile without fresh approval.

After login, all account-side work must happen in the same visible real browser session. If that session cannot be controlled, the skill should stop and ask whether the user wants a manual fallback with pasted job text, screenshots, or takeover instructions.

## Core Workflow

1. Prepare a local profile or resume summary.
2. Tell Codex whether you want internship or full-time roles.
3. Provide target filters such as role, city, salary floor, seniority, company type, work mode, and deal-breakers.
4. Codex opens the Boss login page in a visible Chrome or Edge CDP session using `boss_cdp.py launch`.
5. You complete login and any verification directly in the visible browser.
6. Codex resumes in that same authenticated browser session.
7. Codex collects up to 15 visible jobs for the confirmed target type.
8. Codex checks the CSV log, scores jobs, sorts them, and recommends `apply`, `maybe`, or `skip`.
9. If you approve a specific job or delegate a bounded batch, Codex applies only to eligible jobs in descending score order.
10. After each successful application or opening message, Codex appends the company and role to `boss-applications.csv`.
11. After each batch, Codex checks recent HR replies for companies touched in the run and sends only safe delegated replies.
12. If the run is open-ended and F8 has not been pressed, Codex continues directly to the next 15-job batch.

## Delegated Authorization

The skill supports delegated actions, but only inside clear boundaries.

Specific commands such as `apply job 5`, `apply this job`, `continue this HR chat for me`, `投递第 5 个`, or `继续这个岗位的沟通` can authorize one unambiguous job or chat.

A broader command can authorize repeated 15-job batches only when the scope is bounded by:

- Confirmed target type: internship or full-time.
- Search filters and deal-breakers.
- Score threshold and default decision rule.
- Per-batch or total application cap, if provided.
- Same visible authenticated Boss browser session.
- F8 stop flag remaining clear.

Delegation never covers login/security steps, identity verification, resume uploads, account changes, salary negotiation, offer decisions, suspicious off-platform requests, or facts not present in the user's profile.

## Job Scoring

The job-fit rubric is stored in `boss-job-apply-assistant/references/job-fit-rubric.md`.

Jobs are scored out of 100 points:

- Job type match: 15 points.
- Role match: 15 points.
- Required skills: 20 points.
- Resume evidence: 15 points.
- Experience and seniority: 10 points.
- Location and work mode: 8 points.
- Compensation and constraints: 7 points.
- Industry and growth fit: 5 points.
- Communication quality: 5 points.

Decision rules:

- `apply`: 78-100 and no hard deal-breaker.
- `maybe`: 65-77, or strong upside with a manageable gap.
- `skip`: below 65, a hard deal-breaker, suspicious posting, or user preference conflict.

Hard deal-breakers include the wrong job type, salary clearly below minimum, unacceptable location or work mode, seniority mismatch, required credentials the user does not have, fees/deposits, suspicious training payments, and early off-platform private-information requests.

## HR Message Policy

The HR message policy is stored in `boss-job-apply-assistant/references/message-policy.md`.

Messages should be:

- Truthful and based only on the user's resume/profile or explicit instructions.
- Short, usually 2-4 Chinese sentences for first contact unless the user asks otherwise.
- Specific to the visible job requirements.
- Polite and easy for HR to answer.
- Careful about uncertainty instead of pretending to know hidden details.

The default opening-message shape is:

```text
您好，我对贵司的<岗位名称>很感兴趣。我的经历中有<1个最相关经验/技能>，也做过<1个项目或成果>，和岗位中提到的<岗位需求>比较匹配。想进一步了解这个岗位的团队方向和后续流程，方便的话可以沟通一下吗？
```

After an approved greeting or delegated chat start, the skill may send at most one proactive follow-up for that same job:

```text
也想进一步了解一下这个岗位主要的数据分析方向、实习周期和后续流程，方便的话可以介绍一下吗？
```

It must pause before repeated follow-ups, salary negotiation, offer terms, exact interview scheduling, private information, identity/account steps, suspicious requests, or any answer requiring facts outside the profile.

## Browser Control Design

The first Boss login page open is deliberately narrow:

```powershell
python boss-job-apply-assistant/scripts/boss_cdp.py launch --port 9333 --url https://www.zhipin.com/web/user/?ka=header-login
```

Before the login page is open, the skill should not use Computer Use, Playwright, in-app Browser, window discovery, screenshots, or app listing. This keeps the login handoff predictable: open a visible local Chrome/Edge page and let the user complete all account-security steps directly.

After login, the skill prefers the same visible authenticated browser session through:

1. `$computer-use:computer-use` on Windows when available.
2. Codex in-app Browser if it controls the same visible authenticated tab.
3. A headed persistent Playwright/CLI browser session if needed.
4. The ordinary Chrome/Edge CDP session through `boss_cdp.py`.

It should never switch logged-in work to a separate headless browser, in-memory context, logged-out scrape, HTTP shortcut, API call, or mobile mirror.

## Scripts

### `boss_cdp.py`

Controls a visible Chrome or Edge Boss session through a local DevTools/CDP port. It prints JSON results and is used for browser launch, status checks, visible UI search, job-card extraction, recent contact scanning, job inspection, and delegated message sending.

Common commands:

```powershell
python boss-job-apply-assistant/scripts/boss_cdp.py launch --port 9333
python boss-job-apply-assistant/scripts/boss_cdp.py launch --port 9333 --url https://www.zhipin.com/web/user/?ka=header-login
python boss-job-apply-assistant/scripts/boss_cdp.py status --port 9333 --query 数据分析实习
python boss-job-apply-assistant/scripts/boss_cdp.py search 数据分析实习 --port 9333
python boss-job-apply-assistant/scripts/boss_cdp.py jobs --port 9333 --limit 15
python boss-job-apply-assistant/scripts/boss_cdp.py contacts --port 9333 --limit 30
python boss-job-apply-assistant/scripts/boss_cdp.py inspect-job --port 9333 --company <company> --role <role>
python boss-job-apply-assistant/scripts/boss_cdp.py apply-message --port 9333 --company <company> --role <role> --message <text>
```

The helper classifies page states such as `results`, `homepage`, `homepage_redirect`, `login_required`, `security_check`, and `lost_control`. It uses visible page text and selectors, and it is not a backend API client.

`apply-message` is a delegated fast path for one verified job. It inspects the visible job card, clicks `立即沟通` when available, handles `继续沟通` when present, verifies that the active chat target contains the expected company, inserts the delegated message, and sends it once.

### `boss_application_log.py`

Maintains `boss-applications.csv` for restart-safe deduplication.

Check before applying:

```powershell
python boss-job-apply-assistant/scripts/boss_application_log.py check --log boss-applications.csv --company <company> --role <role>
```

Append after a confirmed successful application, chat start, or opening message:

```powershell
python boss-job-apply-assistant/scripts/boss_application_log.py add --log boss-applications.csv --company <company> --role <role> --target-type internship --location 上海 --action apply
```

The CSV stores:

- `timestamp`
- `company`
- `role`
- `target_type`
- `location`
- `action`
- `notes`
- `dedupe_key`

Rows are not added for failed, blocked, ambiguous, skipped, drafted-only, or stopped actions.

### `boss_stop_hotkey.py`

Provides the F8 stop control for delegated batch runs. By default, the stop flag is stored at `C:\tmp\boss-apply-stop.flag`.

```powershell
python boss-job-apply-assistant/scripts/boss_stop_hotkey.py clear
python boss-job-apply-assistant/scripts/boss_stop_hotkey.py status
python boss-job-apply-assistant/scripts/boss_stop_hotkey.py listen
```

`listen` waits for F8 and then creates the stop flag. The skill checks the flag before every outward apply/chat/send/reply action and between batches. If F8 is pressed, no further applications or messages should be sent.

The `listen` command requires the Python package `keyboard`. If it is unavailable, the skill can still use `clear` and `status` with a manually managed stop flag.

## Profile Template

A profile template is provided at `boss-job-apply-assistant/assets/profile-template.md`.

Use it as a local copy for your own resume/search preferences. Keep real private data outside the skill package. Useful fields include:

- Basic profile and education.
- Target cities, roles, salary, work mode, and seniority.
- Technical skills, domain knowledge, tools, certifications.
- Projects and evidence.
- Deal-breakers.
- Preferred HR communication tone.

## Repository Layout

```text
boss-skill/
├── boss-job-apply-assistant/
│   ├── SKILL.md
│   ├── agents/
│   │   └── openai.yaml
│   ├── assets/
│   │   └── profile-template.md
│   ├── references/
│   │   ├── boss-web-workflow.md
│   │   ├── job-fit-rubric.md
│   │   └── message-policy.md
│   └── scripts/
│       ├── boss_application_log.py
│       ├── boss_cdp.py
│       └── boss_stop_hotkey.py
├── docs/
│   └── superpowers/
│       ├── plans/
│       └── specs/
├── tests/
│   ├── test_boss_application_log.py
│   ├── test_boss_cdp.py
│   ├── test_boss_skill_policy.py
│   └── test_boss_stop_hotkey.py
├── .gitignore
└── README.md
```

## Skill Files

`boss-job-apply-assistant/SKILL.md` is the main instruction file. It defines the operating boundary, required inputs, delegated authorization model, workflow, confirmation card, batch review output, post-batch message output, and tracking rules.

`boss-job-apply-assistant/agents/openai.yaml` provides OpenAI interface metadata and a default prompt that activates the skill with the intended browser-control and batch-application behavior.

The `references/` directory contains focused policies that the skill loads only when needed:

- `boss-web-workflow.md`: visible browser session, login handoff, CDP, Computer Use, search, batch screening, CSV logging, message checks, and fallbacks.
- `job-fit-rubric.md`: scoring rubric, penalties, decision thresholds, and hard deal-breakers.
- `message-policy.md`: truthful HR message drafting, follow-up rules, delegated conversation rules, and confirmation requirements.

## Testing

Run the test suite from the repository root:

```powershell
python -m unittest discover tests
```

Or run focused tests:

```powershell
python -m unittest tests.test_boss_skill_policy
python -m unittest tests.test_boss_cdp
python -m unittest tests.test_boss_application_log
python -m unittest tests.test_boss_stop_hotkey
```

The tests cover policy text expectations, CDP page classification and helper behavior, CSV deduplication, and the F8 stop flag helpers.

## Operational Notes

- The default application log `boss-applications.csv` is ignored by Git because it is local operational state.
- CDP browser profiles such as `.boss-cdp-profile-*/` are ignored by Git because they are local browser data.
- `.playwright-cli/`, Python bytecode, and cache directories are ignored.
- The default CDP profile path in `boss_cdp.py` is `C:\tmp\boss-cdp-profile`.
- The default CDP port is `9333`.
- The default visible Boss home URL is `https://www.zhipin.com/shanghai/?seoRefer=index`.

## Example Codex Request

```text
Use $boss-job-apply-assistant. I want data analyst internship roles in Shanghai. Use my local profile at C:\Users\me\job-profile.md. Avoid unpaid internships, training companies, and roles requiring more than 5 days per week. Screen 15 jobs, score them, and show me the ranking before applying.
```

For delegated batch application:

```text
Use $boss-job-apply-assistant. Target internship only. Apply to eligible jobs with score 78 or above in 15-job batches, send the default follow-up after the greeting, check HR replies after each batch, and continue until I press F8.
```

Codex should still stop for login/security, ambiguous job targets, unsafe HR replies, salary/offer commitments, private information, browser-control loss, or any other hard boundary.

## Status

This skill is built for local assisted use, especially on Windows with a visible Chrome/Edge browser and optional Computer Use support after login. It is not a fully autonomous job bot, not a credential handler, and not a platform-bypass tool. The goal is practical speed with clear human control at the moments that matter.
