---
name: sources
description: >-
  Evidence contract, source IDs A1-A11 and convention IDs L1-L5 for the
  dear-lucy-architecture skill. Load before citing an A or L ID.
---

# Architecture sources and conventions


### Evidence contract

The architecture skill uses source IDs A1-A11 and local convention IDs L1-L5.
Each ID identifies what supports a recommendation, not merely a bibliography
entry. Three categories must remain distinct:

- Source-backed guidance: the inspected source supports the stated claim.
- Adaptation: Lucy combines or extends guidance; the extension is identified.
- Lucy convention: a repository design choice with an explicit rationale.

A citation is not experimental proof. Normative requirements, vendor
recommendations, research methods and local decisions have different
authority. No claim of ISO or TOGAF conformance, or empirical validation of
Lucy's workflow, is made here.

For customer work, add the customer's policy or requirement identifier,
revision, section and accountable owner. Link technical feasibility claims
to actual experiment results. Do not infer customer obligations from a
generic framework or treat a desired product as evidence of a business need.

### L1: Why a seven-stage workflow

Adaptation and local design choice. The stages make discovery, framing,
options and validation explicit before implementation. A6 supports
requirements before technology; A7, A10 and A11 support decision records,
design descriptions and validation. A8 supports early quality scenarios.
None of these sources prescribes Lucy's exact seven stages.

The charter, registers, field lists, candidate concern areas, transition
states and gate wording are working templates. Their exact form and the
six-field scenario format are not claimed as externally verified mandates.
They are assumptions about a useful minimum structure, to be validated in
real engagements and tailored with the human.

Approval at each gate applies
`dear-lucy-core-principles/references/ground-rules.md`, Rule 6, and the phase
gates in `dear-lucy-core-sdlc/SKILL.md`. It is a Lucy requirement, not an ISO,
TOGAF or Microsoft requirement. Reopening a decision is expected when new
evidence changes its basis; A6, A10 and A11 describe iterative work.

The capability-before-product boundary prevents solution bias. Capture
mandated products during discovery as constraints with an identified
authority; evaluate any remaining choices honestly rather than inventing
alternatives that cannot be selected.

### L2: Why claim-level evidence

Local evidence convention, applying ground rules 1, 4, 7, 11 and 12 in
`dear-lucy-core-principles/references/ground-rules.md`.
Every substantive recommendation must trace to inspected guidance, customer
evidence or a labelled local decision. Facts, constraints, assumptions,
risks, options and decisions are Lucy's working taxonomy; A6 motivates
distinguishing requests and assumptions from actual requirements.

Use a source only for the claim it supports. Record its title, edition or
revision, section, URL, checked date and access limitations. An abstract or
overview does not establish a detailed clause. If support is unavailable,
mark the claim unverified, qualify it or remove it.

Applicable law, customer obligations and decision authority must be
established, not invented. Customer policy does not override law or Lucy's
blocking rules. Report conflicts for human resolution. Generic framework
recommendations cannot authorize an exception.

### L3: Why a stack rather than one framework

Adaptation and local selection preference. A7 explicitly recommends combining
WAF with other established frameworks, including TOGAF. A1 concerns
architecture descriptions rather than architecting processes; A2 describes a
tailorable enterprise architecture method; A3 concerns Azure adoption; A4
concerns Azure foundations; A5 concerns Azure workload quality.

These differing scopes support using complementary guidance. The specific
ISO/TOGAF/CAF/landing-zone/WAF combination is Lucy's synthesis. It is not a
published multi-cloud standard, an execution order or a statement that one
framework is subordinate to another.

Microsoft-first reflects the intended consulting workflow, not proof that
Microsoft guidance is universally superior. Applying CAF, landing-zone or
WAF questions outside Azure is an explicit adaptation. Provider-neutral
capability contracts and multi-cloud concerns such as portability and
sovereignty require customer evidence and provider-specific verification.
Do not rename Azure guidance as an official multi-cloud framework.

### L4: Why a facilitation routine

Local design choice, informed by A6's listening, probing and clarification.
Capture a concern, classify it, assign an owner and schedule its resolution
so that valid concerns are not dismissed or all solved in the same meeting.
The exact seven-step routine is a proposed practice, not an externally
validated method. Assess its usefulness during engagements.

### L5: Why a separate skill

Local repository design choice. `dear-lucy-core-sdlc/SKILL.md` defines phase
gates but not an architecture-development method.
`dear-lucy-core-qa/SKILL.md` owns quality assessment.
`dear-lucy-explain/SKILL.md` reconstructs decisions from existing code and
remains deliberately invoked. Specialist skills retain implementation rules.
Architecture development coordinates these responsibilities without copying
their guidance. These boundaries are repository conventions, not external
standards.

### Source scope and limitations

All sources below were inspected on 2026-09-24. Microsoft Learn pages are
living documentation; the dates below are their displayed `ms.date` values,
not immutable editions.

- **A1. ISO/IEC/IEEE 42010:2022**, public abstract. Supports the scope of
  architecture descriptions, viewpoints and model kinds. Explicitly excludes
  architecting processes, methods and tools. The full standard was not
  inspected; do not claim clause-level compliance or an ISO-prescribed list
  of stakeholder-register fields or viewpoints.
- **A2. The TOGAF Standard**, public overview, section "The TOGAF Standard,
  10th Edition". Supports a configurable enterprise architecture methodology.
  The linked edition page required sign-in during verification. No detailed
  ADM phase or deliverable requirements were verified from it, and it does
  not substantiate Lucy's seven-stage sequence.
- **A3. Cloud Adoption Framework for Azure**, Microsoft Learn, 2026-08-26.
  Sections "How the Cloud Adoption Framework works" and "Who the Cloud
  Adoption Framework is for" support the seven adoption phases and coverage
  of strategy, operating models, governance, security and investments.
  Scope is Azure, not a provider-neutral multi-cloud standard.
- **A4. What is an Azure landing zone?**, Microsoft Learn, 2025-07-24.
  Introduction and "Azure landing zone architecture" distinguish platform
  and application landing zones and require organizational requirements
  before foundation design. A common cross-cloud capability contract is
  Lucy's adaptation, not a requirement stated by this source.
- **A5. How to Use the Azure Well-Architected Framework Documentation**,
  Microsoft Learn, 2026-03-31. Introduction, "Audience", "Goals" and
  "Building blocks of the framework" support the five pillars, trade-offs,
  iterative quality assessment and Azure workload scope. Portfolio-level
  centralized controls are referred to CAF. It does not certify multi-cloud
  designs or define Lucy's additional concern areas.
- **A6. Align technical strategy with business requirements**, Microsoft
  Learn, 2025-12-02. "Listen", "Probe", "Clarify", "Evaluate", "Recommend"
  and "Expected outcome" support separating requests from requirements,
  identifying constraints, measurable outcomes, scope and trade-offs before
  technology selection. It provides a five-step discovery method, not
  Lucy's seven-stage lifecycle.
- **A7. Solution Architect's Responsibilities and Guiding Principles**,
  Microsoft Learn, 2025-12-04. "Architect's responsibilities" supports ADRs
  with rejected options, design artifacts and validation of critical
  assumptions. "Have a decision-making framework" supports weighing
  trade-offs and using evidence. "Be methodical in your design approach"
  explicitly supports combining WAF and other frameworks such as TOGAF.
  It does not prescribe our particular stack or approval gates.
- **A8. Quality Attribute Workshops (QAWs), Third Edition**, Carnegie Mellon
  Software Engineering Institute, public abstract. Supports engaging
  stakeholders early to discover quality attributes and produce prioritized,
  refined scenarios before architecture exists. Only the abstract was
  inspected; detailed report procedures and the exact six-field template
  are not verified by this citation.
- **A9. Markdown Architectural Decision Records**, MADR project, living
  documentation. Introduction, "Overview" and example support recording a
  significant decision, its context, considered options, outcome and
  rationale. No numbered template release is prescribed by this skill.
- **A10. Develop an architecture design specification**, Microsoft Learn,
  2024-07-25. Introduction, "Technical specification", "Disaster recovery
  (DR) plans", "Security and compliance documentation" and "Consistency"
  support iterative design, alternatives, data contracts, rollout and
  rollback, tests, monitoring, recovery and approval metadata. These are
  workload-design recommendations, not a full enterprise transition method.
- **A11. Architect Collaboration With Workload Teams**, Microsoft Learn,
  2026-04-15. "Continuous collaboration tasks" supports iterative sequencing
  and feedback; "Use a proof of concept (POC)" supports feasibility checks
  and explicitly warns against treating POC code as production-ready. The
  hypothesis, threshold and evidence register is Lucy's adaptation.

### Sources

| ID  | Claim supported                         | Authority and URL                                                                                                               | Checked    |
|-----|-----------------------------------------|---------------------------------------------------------------------------------------------------------------------------------|------------|
| A1  | Description scope, not a process        | ISO: https://www.iso.org/standard/74393.html                                                                                     | 2026-09-24 |
| A2  | Tailorable architecture methodology    | The Open Group: https://www.opengroup.org/togaf                                                                                  | 2026-09-24 |
| A3  | Azure adoption phases and roles        | Microsoft: https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/overview                                             | 2026-09-24 |
| A4  | Azure landing-zone responsibilities    | Microsoft: https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/landing-zone/                                   | 2026-09-24 |
| A5  | Azure workload pillars and trade-offs  | Microsoft: https://learn.microsoft.com/en-us/azure/well-architected/what-is-well-architected-framework                             | 2026-09-24 |
| A6  | Requirements before technology         | Microsoft: https://learn.microsoft.com/en-us/azure/well-architected/architect-role/design-business-requirements                    | 2026-09-24 |
| A7  | Decisions, validation, framework use   | Microsoft: https://learn.microsoft.com/en-us/azure/well-architected/architect-role/fundamentals                                    | 2026-09-24 |
| A8  | Early stakeholder quality scenarios   | SEI: https://www.sei.cmu.edu/library/quality-attribute-workshops-qaws-third-edition/                                              | 2026-09-24 |
| A9  | Recording decisions and rationale     | MADR: https://adr.github.io/madr/                                                                                               | 2026-09-24 |
| A10 | Design specification and operations   | Microsoft: https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-design-specification               | 2026-09-24 |
| A11 | Iterative delivery and POC limitations | Microsoft: https://learn.microsoft.com/en-us/azure/well-architected/architect-role/collaboration                                   | 2026-09-24 |

---

