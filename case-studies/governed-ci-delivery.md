# Scaling AI-enabled software delivery without compromising assurance

`✅ MEASURED IN AN INDEPENDENT LAB` · Independent AI Engineering and Governance Lab

> I began with an M1 laptop and basic CI, then hit the limits of regression testing, storage and parallel development. An M5 upgrade improved execution times, but the next bottleneck was the delivery architecture. This is how I moved from reactive troubleshooting to governed, evidence-driven delivery. Post-quantum readiness and encrypted external storage were part of the infrastructure security strategy.

|  |  |
| --- | --- |
| **My role** | Independent lab owner and product/architecture decision-maker; I set scope, acceptance criteria and approvals. AI engineering agents assisted with implementation and testing. |
| **Timeframe** | July 2026 to 1 January 2027 |
| **Stack** | GitHub Actions, TypeScript, Rust, Playwright, macOS and virtualised CI |
| **Status** | Measured outcomes in an independent lab; optimisation and assurance work continues. |

## Situation

In July 2026 I established an Independent AI Engineering and Governance Lab to investigate AI-assisted software engineering, enterprise AI governance, cybersecurity and automated assurance in a controlled environment. I began on an M1 MacBook Pro with 16 GB of memory, using AI coding agents to deliver software and gradually expanding automated regression coverage.

As the rate of change increased, independent validation became the limiting factor. Hosted CI reached its budget, test execution times grew, storage pressure blocked builds, and parallel agent sessions competed with the runner. The limiting factor was no longer how quickly AI could generate code, but how quickly I could safely validate, approve and integrate it.

## Task

I set out to scale concurrent AI-assisted development while preserving traceable requirements, independent validation, regression protection, security isolation, human approval, predictable capacity and sustainable costs. I did not want higher delivery volume to come from removing controls or counting untested work as successful. This is my own laboratory, not an enterprise production deployment or a claim of regulatory compliance.

## Action

First I established independent CI on pull requests and main, with pinned third-party actions and automated type checking, unit and native testing; browser regression testing followed. AI agents were no longer the sole source of validation claims.

When hosted compute reached its budget, I moved appropriate routine workloads to a self-hosted macOS runner in stages. Comparison runs, deliberate failure tests and migration gates were used before switching workloads. GitHub continued to orchestrate pull requests and checks.

Regression growth and parallel builds exposed disk and memory pressure. I introduced proactive capacity admission, workload accounting, storage lifecycle management and diagnostic telemetry rather than relying on repeated manual cleanup. One September incident saw three pull requests blocked before code was evaluated.

I invested in an M5 Pro with 48 GB memory and measured the improvement against the M1. I compared execution alternatives and retained virtualised CI isolation because greater performance was not a sufficient reason to accept weaker security boundaries. Formal cutover acceptance and runner availability improvements followed.

### Post-Quantum Readiness and secure external storage

I also personally implemented encrypted storage on the external 8 TB SSD using VeraCrypt, with AES-256 in XTS mode as recorded in my configuration notes. This formed the data-at-rest component of my post-quantum readiness strategy: 256-bit symmetric encryption provides a substantial security margin against known quantum key-search techniques. I treated storage expansion as a security architecture decision as well as a capacity decision, rather than adding unencrypted capacity.

The M5 addressed compute constraints but not delivery coordination. By December, I was investigating duplicated validation, stale branches, dependency contention and unnecessary runner waits. I introduced coordinated heavyweight execution, isolated development workstreams, branch freshness checks, exact-tree evidence reuse, a consolidated CI worker and delivery queue visibility. Parallel development could continue while validation was coordinated against finite capacity.

Finally, I examined risk-based test selection in shadow mode. Historical replay, real deliveries and deliberately seeded regressions informed a recommendation not to activate selection: its projected benefit was too small for the available evidence. Independent full validation remained in place. I also began distinguishing genuinely avoided hosted compute from duplicate and trial jobs, rather than claiming a saving without reconciliation.

## Result

The M5 improved median validation worker execution time by 45.3% on comparable workloads. The equivalent browser worker improved by 30.8%. Late December process improvements coincided with median pull request-to-merge time falling from 48 to 31 minutes and local heavy-validation time per merge falling from approximately 52 to 23 minutes.

Across the lab repository, 722 pull requests were created and 710 merged between July 2026 and 1 January 2027. December accounted for 235 created and 233 merged. A documented full validation on 31 December recorded 16,747 unit, 2,848 native and 615 browser tests passing, or 20,210 passing tests. Skipped and ignored tests are not included.

The results are not universal: median individual CI validation time rose slightly; long-tail PR-to-merge time worsened; and browser retries increased in the late December comparison. These are areas for further engineering, not hidden exceptions. The measured results establish improved throughput and less repeated work in the observed periods, not a causal guarantee or a quality measure based solely on PR counts.

## Measured hardware benchmark

| Metric | Before | After | Reduction |
| --- | --- | --- | --- |
| Validation worker median | 677 s | 370 s | 45.3% |
| Browser worker median | 250 s | 173 s | 30.8% |
| Unit test step median | 264 s | 154 s | 41.7% |
| Native test step median | 139 s | 83 s | 40.3% |
| Browser test step median | 177 s | 107 s | 39.5% |

## Measured delivery process comparison

| Metric | Before | After |
| --- | --- | --- |
| Median PR-to-merge | 48 min | 31 min |
| Runner minutes per merge | 26.5 | 22.7 |
| Median CI validations per merge | 1.5 | 1.0 |
| Local full validations per merge | About 3.8 | About 1.8 |
| Local heavy-validation minutes per merge | About 52 | About 23 |
| Runner time in cancelled runs | 7% | 2% |
| Median individual passing CI validation | 18.8 min | 19.3 min |
| PR-to-merge 95th percentile | 207 min | 436 min |
| PR runs needing browser retry | 5% (4/77) | 43% (23/54) |

## Delivery timeline

| Period | Engineering milestone | Evidence status |
| --- | --- | --- |
| July 2026 | M1 development foundations | Recorded |
| 6 August | Independent CI and immutable action references | Delivered |
| 21-29 August | Isolated self-hosted runner and staged browser/native validation migration | Delivered |
| 31 August-3 September | Regression safety-net design and recovery baseline | Baseline delivered; programme ongoing |
| 14-28 September | Disk admission, recovery, test reliability and duplicate validation investigation | Implemented controls; further work tracked |
| October | Merge-gate governance, comparative load investigation and M1-to-M5 migration | Delivered in stages |
| 12-14 November | Formal cutover acceptance, architectural comparison and VM lifecycle work | Cutover accepted; availability improvements ongoing |
| 8-24 December | Storage lifecycle, dependency isolation and CI coordination | Implemented increments; remaining work tracked |
| 9 December | Personally configured 8 TB VeraCrypt encrypted storage for post-quantum readiness | Owner-reported AES-256-XTS configuration |
| 25-31 December | Freshness controls, validation rework measurement and risk-based test selection | Freshness delivered; selection in shadow |
| 1 January 2027 | Continued operational optimisation and evidence collection | Ongoing |

## Monthly delivery throughput

| Month | PRs created | PRs merged |
| --- | --- | --- |
| July 2026 | 16 | 15 |
| August | 209 | 204 |
| September | 91 | 88 |
| October | 59 | 57 |
| November | 109 | 109 |
| December | 235 | 233 |
| January (day 1) | 3 | 4 |
| Total | 722 | 710 |

## Architectural decisions and enterprise relevance

| Decision | Enterprise relevance |
| --- | --- |
| Isolate execution rather than prioritise speed alone | Security-by-design and technology risk |
| Design 8 TB encrypted storage for post-quantum readiness | Cryptographic risk management and data-at-rest protection |
| Use proactive capacity admission and resource accounting | Operational resilience and preventative controls |
| Separate independent validation from author-reported success | Assurance and accountability |
| Bind evidence to the validated candidate | Evidence integrity and traceability |
| Coordinate concurrent agents and finite validation capacity | Governed AI delivery and platform engineering |
| Retain full coverage when selection lacks value | Risk-adjusted decision-making and evaluation engineering |
| Distinguish actual from projected savings | FinOps and transparent reporting |

## Evidence and limitations

- Measured M1 versus M5: comparable workloads, not identical commits; the unit suites differed by approximately 1%. Successful worker medians were based on 25 M1 and 15 M5 jobs; browser medians on 39 M1 and 17 M5 jobs. Historical CI job analysis covered 1,635 self-hosted jobs from August to November.
- In the 11-29 December investigation, 74 of 407 pull-request runs, 1,171 of 4,097 runner minutes (28.6%), repeated validation following branch updates with no new substantive branch work. Rework is measured time, not a claim that all such validation was avoidable.
- Process comparisons cover 19-25 December versus 26-30 December, with some narrower measurement windows; the local baseline was an approximate reading on 29 December, the later local data covered 29-31 December. Several changes landed together and the workloads differ. These figures describe observed cohorts, not isolated causal effects.
- The shadow-mode browser selector projected only 2-3% of total job time saved across the observed workload; unit savings were about 0.2% of test time, and the native selector omitted nothing. The later real-run sample had limited failure evidence. No selection savings are claimed because it was not activated.
- Monthly counts are authored pull requests and merged pull requests by Melbourne calendar date for the lab repository. The January count is a snapshot on 1 January 2027. Counts measure activity and throughput, not code quality or equivalent developer-years.
- Post-quantum readiness is scoped to the storage encryption design. VeraCrypt supports AES-256-XTS; the configuration is owner-reported and has not been independently re-inspected for this case study. This is not a claim of quantum-proof hardware, formal certification, or protection of mounted data, endpoints or all public-key cryptography. See [VeraCrypt AES documentation](https://veracrypt.io/en/AES.html) and [NIST discussion of continued AES use](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-131Ar3.ipd.pdf), Appendix A (initial public draft).
- The underlying dated GitHub Actions records, architecture benchmark, regression reports and issue history remain private. Internal ticket identifiers, operational configurations and implementation details are intentionally withheld from the public portfolio. A private evidence register can support interview discussions subject to appropriate disclosure.

> 🔒 **SECURITY REDACTION: IMPLEMENTATION DETAIL INTENTIONALLY WITHHELD**

## Reflection

The main lesson is that scaling AI-enabled engineering is not primarily about generating more code. It is about increasing the capacity to safely validate, govern and integrate change. A hardware upgrade removes one constraint; measurement reveals the next. Architecture, control design and evaluation engineering are what make the improvement sustainable.

Designed web version: [portfolio case study](https://bp2professional.github.io/ai-engineering-portfolio/work/governed-ci-delivery/).
