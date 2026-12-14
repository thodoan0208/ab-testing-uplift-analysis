# Business case and experiment charter

A fictional omnichannel retailer wants profitable incremental growth rather than higher attributed conversion alone. Acquisition channels are Google Ads, Meta Ads, TikTok Ads, email and organic. The separate paid-media fact is contextual, not an experiment cost or attribution table. All amounts are synthetic USD.

| Experiment | Control | Treatment | Primary (ITT) | Planning baseline / MDE | Users |
|---|---|---|---|---|---:|
| Campaign | Baseline messaging | Targeted creative/contact | Purchase | 10% / 2 pp | 24,000 |
| Landing | Existing landing page | Revised experience | Purchase | 12% / 2 pp | 16,000 |
| Onboarding | Existing onboarding | Streamlined flow | Activation | 30% / 3 pp | 16,000 |
| Promotion | Baseline 5% discount | Offer 35% when exposed | Purchase | 14% / 2 pp | 18,000 |

Each user belongs to one experiment only. Randomization is Bernoulli with probability 0.5; assigned arm is the analysis group even if the experience is not delivered. Assignment October 1–28, 2026; observe days 0–6 inclusive; data cutoff November 4. Do not peek or extend based on interim significance. The simulation uses day-level timestamps; these are not precise exposure times.

Primary null: treatment and control have equal probabilities. Two-sided family alpha 5%; use Holm across four tests. Sample planning uses conservative Bonferroni alpha / 4, 80% power, equal arms, normal approximation; planned minimum per arm 5,458 / 6,305 / 5,346 / 7,108. MDE is a planning target rather than a significance threshold. No optional stopping.

Screen SRM at p < 0.001. Candidate rule: positive primary difference, Holm p < .05, no SRM flag and both nominal guardrail intervals satisfy contribution lower bound >= -$0.25/user and refund-risk upper bound <= 0.5 pp. These illustrative thresholds are design choices, not approved real-world standards. Guardrails are exploratory; plan powered noninferiority tests and account for multiplicity in a real experiment. Inconclusive is not proof of no effect.

Stakeholders: Growth owns acquisition and contact policy; Product owns landing and onboarding; Merchandising owns discount and margin policy; Analytics owns design, instrumentation, reproducibility and decision analysis.
