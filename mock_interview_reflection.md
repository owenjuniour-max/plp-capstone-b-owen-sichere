# Mock Interview Reflection (Assignment 6B)

## Session Details
- **Candidate:** Owen Sichere (`owenjuniour@gmail.com`)
- **Interviewer:** Elijah Agoiwelim (`agoiwelimelijah@gmail.com` — PLP Data Analytics Peer)
- **Date & Format:** 2026-12-08 · 20-minute live peer mock interview (10 minutes candidate Q&A + 10 minutes feedback and role swap via Google Meet)

---

## What Went Well
- **Clear Capstone Storytelling:** Summarised the KopaFlow Digital Finance problem (KES 202.66M disbursed across 4,800 loans, 17.90% default compressing net yield to 4.69%) and quantified recommendations (+180 to +230 bps yield recovery) concisely in under two minutes.
- **Strong Technical Ownership:** Confidently walked through how I solved the 1-to-many `repayments` fan-out bug in Q1 using a `WITH loan_dpd AS (...)` CTE before `LEFT JOIN`ing, and explained why grouped median imputation by `risk_tier` protects income estimates from outliers.
- **Connecting Statistics to Business Decisions:** Translated the Chi-Square ($\chi^2 = 189.85$) and Welch's $t$-test ($t = 7.24$) findings directly into actionable credit policy (mandatory USSD KYC gates and Tier C ticket caps) rather than stopping at raw `p`-values.

## What I Will Improve
- **Lead with the Direct Definition First:** On foundational questions like explaining a `LEFT JOIN` or what a `p`-value means, I tended to jump quickly into project details; Elijah noted that stating a crisp one-sentence textbook definition first before giving the KopaFlow example makes answers easier for non-technical interviewers to follow.
- **Pacing the "Sudden Drop in Sales" Framework:** I covered all five diagnostic steps (data integrity check, channel/region segmentation, funnel decomposition, operational/KYC checks, and revenue impact), but rushed slightly through funnel decomposition—slowing down and explicitly structuring "Step 1 through Step 5" will sound calmer and more executive.
- **Linking Domain Experience Earlier:** I should weave my BCom Finance background and CloudFactory data-annotation QA discipline into my "Tell me about yourself" opener instead of waiting until the end.

## Concrete Practice Plan (Next 7 Days)
1. **Days 1–2 (Crisp Technical Definitions):** Practice delivering 30-second "definition + project example" answers out loud for `LEFT JOIN`, missing data strategies, mean vs. median, and `p`-value until each fits cleanly under 45 seconds.
2. **Days 3–5 (SQL & Case Drills):** Complete 3 timed SQL problems (`LEFT JOIN`, `GROUP BY ... HAVING`, `LAG`/`RANK`) and walk through 2 metric-drop investigation case prompts daily using the 5-step structure.
3. **Days 6–7 (Portfolio & Applications):** Finalise pinned GitHub repositories, verify all CV and LinkedIn capstone links, and submit tailored applications to Junior Data Analyst and FinTech BI roles.
