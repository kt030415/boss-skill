# Job Fit Rubric

Use this rubric to score one job against the user's resume/profile, chosen job type, and preferences. If a field is missing from the job post or resume, mark it as uncertain instead of guessing.

## Score: 100 Points

- Job type match, 15 points: internship vs full-time matches the user's confirmed choice.
- Role match, 15 points: title and responsibilities match the target data direction.
- Required skills, 20 points: must-have skills match the resume, especially Python, data cleaning, data collection, statistics, modeling, visualization, SQL, or BI tools.
- Resume evidence, 15 points: the resume contains concrete internship, project, course, or certificate evidence for the job.
- Experience and seniority, 10 points: years, education, graduation status, and junior/senior expectations fit.
- Location and work mode, 8 points: city, commute, remote/hybrid/on-site, and relocation needs fit.
- Compensation and constraints, 7 points: salary, internship pay, working hours, and deal-breakers fit.
- Industry and growth fit, 5 points: industry, company stage, domain, and career direction fit.
- Communication quality, 5 points: the posting provides enough detail for a specific HR message and does not look like spam.

## Penalties

Subtract after scoring:

- Minus 20: job type does not match the user's confirmed internship/full-time choice.
- Minus 15: company or role is ambiguous.
- Minus 15: required skill is central and absent from the resume.
- Minus 10: posting is generic, sales-like, training-like, or has weak job detail.
- Minus 10: salary or working hours are unclear and likely below the user's floor.
- Minus 5: resume evidence exists but is weak or not quantified.

## Decision

- `apply`: score 78-100 and no hard deal-breaker.
- `maybe`: score 65-77, or strong upside with a manageable gap.
- `skip`: score below 65, hard deal-breaker, suspicious posting, or user preference conflict.

For delegated batch application, score one 15-job batch at a time, then apply only to `apply` jobs sorted from highest to lowest score. Continue directly to the next batch without another confirmation when the message-page reply check is complete and the F8 stop flag is clear.

## Hard Deal-Breakers

Treat these as skip unless the user explicitly overrides:

- Job type conflicts with the confirmed choice, such as full-time when the user chose internship.
- Salary clearly below minimum.
- Wrong city or unacceptable work mode.
- Seniority far above or below the user's target.
- Required skill, degree, certificate, or language ability that the user does not have and cannot credibly address.
- Posting asks for fees, deposits, unpaid labor, suspicious training payments, or off-platform private information too early.

## Output Notes

Explain the decision with evidence from both the job and resume. Prefer short, concrete statements over generic encouragement. For 15-job batches, keep per-job notes compact and sort by score.
