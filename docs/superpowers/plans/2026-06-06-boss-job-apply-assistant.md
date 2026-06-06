# Boss Job Apply Assistant Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a repository-local Codex skill that supports semi-automated Boss web job discovery, resume-based fit scoring, and HR message drafting with explicit confirmation gates before every outward action.

**Architecture:** Create a single skill folder, `boss-job-apply-assistant`, with a concise `SKILL.md`, three focused reference files, and a bounded visible-browser CDP helper for ordinary Chrome/Edge recovery. Keep Boss login, security checks, applications, and messages gated by visible same-session browser control and user approval/delegation.

**Tech Stack:** Markdown skill files, Codex skill metadata, Python CDP helper, unittest, skill-creator validation scripts, git.

---

## File Structure

- Create: `boss-job-apply-assistant/SKILL.md`
- Create: `boss-job-apply-assistant/references/job-fit-rubric.md`
- Create: `boss-job-apply-assistant/references/message-policy.md`
- Create: `boss-job-apply-assistant/references/boss-web-workflow.md`
- Create: `boss-job-apply-assistant/assets/profile-template.md`
- Create: `boss-job-apply-assistant/scripts/boss_cdp.py`
- Create: `boss-job-apply-assistant/agents/openai.yaml`
- Create: `tests/test_boss_cdp.py`
- Create: `.gitignore`
- Create: `docs/superpowers/plans/2026-06-06-boss-job-apply-assistant.md`

### Task 1: Initialize Skill Skeleton

**Files:**
- Create: `boss-job-apply-assistant/SKILL.md`
- Create: `boss-job-apply-assistant/references/`
- Create: `boss-job-apply-assistant/assets/`
- Create: `boss-job-apply-assistant/agents/openai.yaml`

- [ ] **Step 1: Run skill-creator initializer**

Run:

```powershell
python C:\Users\20307\.codex\skills\.system\skill-creator\scripts\init_skill.py boss-job-apply-assistant --path C:\Users\20307\Documents\boss-skill --resources references,assets --interface display_name="Boss Job Apply Assistant" --interface short_description="Boss search with safe HR drafts" --interface default_prompt='Use $boss-job-apply-assistant to inspect Boss jobs, score fit from my resume, draft HR messages, and ask before every outward action.'
```

Expected: Creates `boss-job-apply-assistant` with `SKILL.md`, `references`, `assets`, and `agents/openai.yaml`.

### Task 2: Write Core Skill Instructions

**Files:**
- Modify: `boss-job-apply-assistant/SKILL.md`

- [ ] **Step 1: Replace the generated `SKILL.md` with final instructions**

Use frontmatter:

```yaml
---
name: boss-job-apply-assistant
description: Semi-automated Boss web job application assistant for resume-based job search, job fit scoring, application preparation, and HR conversation drafting. Use when Codex needs to open or guide Boss web workflows, inspect job postings, compare jobs to a user resume/profile, draft truthful personalized HR messages, track application decisions, or help the user apply to jobs with explicit user approval before every outward action such as clicking apply, starting chat, sending messages, uploading resumes, or continuing HR conversations.
---
```

Expected: `SKILL.md` contains a concise workflow, confirmation gates, reference navigation, and output format.

### Task 3: Add Reference Files

**Files:**
- Create: `boss-job-apply-assistant/references/job-fit-rubric.md`
- Create: `boss-job-apply-assistant/references/message-policy.md`
- Create: `boss-job-apply-assistant/references/boss-web-workflow.md`

- [ ] **Step 1: Add job fit rubric**

Expected: The rubric scores role match, required skills, experience/seniority, location/work mode, compensation, growth fit, and deal-breakers for a total of 100 points.

- [ ] **Step 2: Add message policy**

Expected: The policy requires truthful, concise, personalized messages and bans invented credentials, mass spam, pressure tactics, and unapproved sending.

- [ ] **Step 3: Add Boss web workflow**

Expected: The workflow covers browser opening, login/CAPTCHA handoff, one-job-at-a-time inspection, confirmation gates, and fallback to pasted job text when browser automation is unavailable.

### Task 4: Add Profile Template

**Files:**
- Create: `boss-job-apply-assistant/assets/profile-template.md`

- [ ] **Step 1: Add a privacy-safe profile template**

Expected: The template contains sections for resume summary, target roles, city, salary, skills, projects, constraints, deal-breakers, and communication tone. It must not contain real user private data.

### Task 5: Validate and Commit

**Files:**
- Create: `boss-job-apply-assistant/scripts/boss_cdp.py`
- Create: `tests/test_boss_cdp.py`
- Create: `.gitignore`

- [ ] **Step 1: Add a bounded Chrome/Edge CDP helper**

Expected: The helper launches or connects to a visible ordinary browser, classifies Boss page states, submits visible UI search, recovers in the same visible session when Boss leaves the recommendation list unchanged after query entry, returns structured JSON, and never bypasses login/security checks or calls Boss backend APIs.

- [ ] **Step 2: Add CDP helper regression tests**

Expected: Tests cover homepage redirects vs lost control, login and security handoff, result pages with URL-encoded queries, zero-timeout state sampling, CDP connection diagnostics, selected tab preference, visible-search fallback after UI no-op, and CLI success/error JSON output.

### Task 6: Validate and Commit

**Files:**
- Validate: `boss-job-apply-assistant/SKILL.md`
- Validate: `boss-job-apply-assistant/agents/openai.yaml`
- Validate: `boss-job-apply-assistant/scripts/boss_cdp.py`
- Validate: `tests/test_boss_cdp.py`

- [ ] **Step 1: Run skill validator**

Run:

```powershell
python C:\Users\20307\.codex\skills\.system\skill-creator\scripts\quick_validate.py C:\Users\20307\Documents\boss-skill\boss-job-apply-assistant
```

Expected: Validator reports success.

- [ ] **Step 2: Run helper tests**

Run:

```powershell
python -m py_compile boss-job-apply-assistant\scripts\boss_cdp.py tests\test_boss_cdp.py
python -m unittest discover -s tests -v
```

Expected: Scripts compile and all tests pass.

- [ ] **Step 3: Scan for placeholders**

Run:

```powershell
rg -n "TODO|TBD|FIXME|\?\?" boss-job-apply-assistant
```

Expected: No results.

- [ ] **Step 4: Commit implementation**

Run:

```powershell
git add -- .gitignore boss-job-apply-assistant tests docs/superpowers/plans/2026-06-06-boss-job-apply-assistant.md docs/superpowers/specs/2026-06-06-boss-job-apply-assistant-design.md
git commit -m "Add Boss job application skill"
```

Expected: Creates a commit containing the skill, bounded CDP helper, tests, design spec, and implementation plan.

## Self-Review

Spec coverage: The plan creates the skill folder, core instructions, confirmation gates, fit rubric, message policy, browser workflow, profile template, bounded CDP helper, regression tests, validation, and commit. This covers all requirements in the design spec.

Placeholder scan: The plan uses no unresolved placeholders in file content. The validation task includes an explicit placeholder scan command.

Type consistency: Python helper and unittest paths match the design spec and task list.
