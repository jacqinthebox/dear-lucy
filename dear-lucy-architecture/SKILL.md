---
name: dear-lucy-architecture
description: >-
  Greenfield and major-change architecture method. Load when framing an
  architecture assignment, developing a target architecture, comparing
  solution options, or planning an architecture transition.
---

# Architecture

Architecture starts with the assignment, not the proposed technology.
Source: A6, "Listen" through "Recommend".

Use this skill to move from an organizational problem to an approved
architecture and transition roadmap. Establish applicable obligations,
customer policy and decision authority before applying generic guidance.
Surface conflicts rather than silently overriding a rule. Lucy convention L2.

## Evidence and attribution

Source IDs A1-A11 and convention IDs L1-L5 resolve in
[NOTES.md: dear-lucy-architecture](../NOTES.md#dear-lucy-architecture).
Read the relevant entry before citing its authority.

- **Source-backed guidance:** name the source and supporting section.
- **Adaptation:** identify the sources and explain Lucy's additions or changes.
- **Lucy convention:** cite the recorded rationale, not an external standard.

Every substantive recommendation in an architecture deliverable must trace to
a verified source or a labelled local decision. For customer facts, use the
customer's document, owner and revision. For technical feasibility, retain
test evidence. A reference supports only what it actually says; neither a
standard nor a vendor recommendation proves that a design works.

Record source title, edition or revision, section, URL and checked date.
If only an abstract is accessible, state that limit. If evidence is missing,
label the claim unverified and do not present it as a requirement. L2.

## When to load

Lucy scope convention L5:

- greenfield systems or platforms;
- target architecture development;
- major architecture changes;
- cloud or platform adoption;
- multi-cloud architecture;
- architecture options and trade-offs.

Do not load this skill to assess an existing implementation. Use
`dear-lucy-core-qa` for quality review and `dear-lucy-explain` to reconstruct
decisions from existing code.

## Hard rules

These are Lucy's rules, not a claim that a standard mandates this checklist.

1. Discover the customer's architecture function before introducing a method.
   Adaptation of A2 and A6; L1.
2. Separate facts, constraints, assumptions, risks, options and decisions.
   Lucy taxonomy L2, informed by A6.
3. Do not turn a proposed product into the problem statement. A6, "Listen".
4. Define required capabilities before evaluating products. Adaptation of
   A6, "Clarify" and "Recommend"; L1.
5. Give every concern an owner, viewpoint, artifact and decision point.
   Lucy traceability convention L1; A1 supports architecture descriptions,
   not these exact register fields.
6. Record material decisions and rejected options in ADRs.
   A7, "Architect's responsibilities"; A9.
7. Obtain human approval at every gate before moving to the next stage.
   Lucy approval convention L1, applying ground rule 6.
   Under `dear-lucy-god-mode`, run all stages, record each gate decision
   as proposed, and obtain one approval for the whole package before any
   implementation starts.

## Architecture progression

This seven-stage workflow is Lucy's synthesis, not the TOGAF ADM or an ISO
process. Its stage order, output names and approval gates are local choices
(L1). Refine views and revisit earlier decisions as evidence changes; the
workflow is iterative (A6, "Recommend"; A10, introduction; A11).

### 1. Frame the assignment

Basis: A6, "Probe", "Clarify" and "Expected outcome". The charter format and
sponsor gate are Lucy adaptations (L1).

Establish:

- problem or opportunity;
- public or organizational outcome;
- scope and exclusions;
- sponsor and decision authority;
- success measures;
- known constraints;
- required decision and deadline.

Output: architecture charter.

Gate: sponsor confirms the problem, outcome and scope.

### 2. Discover the architecture context

Basis: A6, "Listen", "Clarify" and "Evaluate"; A2 supports tailoring the
method. The discovery checklist and source register are Lucy's choices (L1).

Discover:

- existing architecture methods and principles;
- architecture roles and review bodies;
- policies, standards and reference models;
- current platforms and cloud foundations;
- existing decisions, roadmaps and audit findings;
- applicable legal and regulatory obligations.

Do not assume that an architecture board, technology reference model, cloud
strategy or landing zone exists.

Output: source register and current-state evidence.

Gate: stakeholders agree on what is known, unknown and assumed.

### 3. Map stakeholders and concerns

Basis: A6 for stakeholder discovery; A1 for architecture descriptions and
viewpoints. The register fields and candidate list below are Lucy's
adaptation, not a prescribed ISO viewpoint set (L1).

For each stakeholder, record:

- desired outcome;
- concern;
- priority;
- viewpoint;
- owner;
- evidence needed;
- decision required.

Candidate concern areas from which to select and define viewpoints:

- context;
- organization and ownership;
- capability;
- information;
- application;
- integration;
- security;
- compliance and sovereignty;
- technology;
- deployment;
- operations;
- reliability;
- performance;
- cost;
- delivery;
- transition;
- governance.

Some areas, such as security and reliability, cut across several views.
Do not assume each topic requires a separate diagram. Define each selected
viewpoint's concerns, intended readers and modelling approach. L1.

Output: stakeholder map, concern register and viewpoint register.

Gate: sponsor and key stakeholders approve the concerns and viewpoints.

### 4. Define drivers and capabilities

Basis: A8 for stakeholder-driven, prioritized quality scenarios; A6,
"Clarify", for measurable requirements. The six-field template below and
capability ownership fields are Lucy's working format (L1), not attributed
to the publicly inspected QAW abstract.

Turn quality expectations into measurable scenarios. Each scenario records:

- source;
- stimulus;
- environment;
- affected part;
- required response;
- measurable threshold.

Define what the organization must be able to do without naming products.
Include ownership and lifecycle for every capability.

Output: architecture-driver catalog and capability map.

Gate: drivers are prioritized, measurable and independent of products.

### 5. Develop and compare options

Basis: A6, "Evaluate" and "Recommend"; A5, "Goals"; A7, "Have a
decision-making framework"; A9. The comparison checklist is Lucy's
multi-cloud adaptation (L1, L3).

Develop more than one viable option. Compare:

- outcome and capability coverage;
- quality-attribute trade-offs;
- trust boundaries and blast radius;
- ownership and operating model;
- compliance and sovereignty;
- provider coupling and portability;
- cost and procurement;
- skills and organizational change;
- transition effort;
- unresolved risks.

Select products such as Radius, Crossplane, Terraform or Kubernetes here,
not before. Capture an existing mandate or product constraint during
discovery, with its authority; do not disguise it as an open choice. A6; L1.

Output: option assessment, risk register and proposed ADRs.

Gate: decision authority selects options for validation.

### 6. Validate risky assumptions

Basis: A7, "Architect's responsibilities"; A11, "Use a proof of concept
(POC)". The evidence fields and gate are Lucy's validation contract (L1).

Use proofs of architecture to answer bounded questions. Every validation
records:

- hypothesis;
- risk if false;
- method;
- retained evidence;
- pass or fail threshold;
- owner;
- dependent decision.

Proof-of-concept code is not production-ready. Retain the findings, then
apply normal engineering standards to production implementation. A11.

Output: validation evidence and updated decisions.

Gate: evidence supports the selected option or the work returns to option
development.

### 7. Describe the target and transition

Basis: A10, "Technical specification", "Disaster recovery (DR) plans",
"Security and compliance documentation" and "Consistency"; A11,
"Continuous collaboration tasks". The view selection, transition states and
approval package are Lucy's adaptation (L1).

Create only the views required by the approved viewpoints. At minimum,
consider:

- system context;
- capabilities and responsibilities;
- logical components;
- information and data flows;
- trust boundaries;
- deployment;
- operations and recovery;
- delivery;
- target operating model;
- transition states and dependencies.

Output: target architecture, accepted ADRs, risk treatment and transition
roadmap.

Gate: decision authority approves the target, residual risks and roadmap.

## Framework stack

Use frameworks for the questions they answer. Do not choose one framework for
the whole assignment. A7, "Be methodical in your design approach", supports
combining frameworks; this particular combination is Lucy convention L3.

| Guidance                      | Purpose and evidence                                          |
|-------------------------------|---------------------------------------------------------------|
| Customer mandate and policy   | Establish obligations and authority: customer evidence; L2    |
| ISO/IEC/IEEE 42010            | Structure architecture descriptions and viewpoints: A1       |
| TOGAF                         | Tailorable enterprise architecture method: A2                |
| Microsoft CAF                 | Azure adoption and operating-model guidance: A3              |
| Azure Landing Zones           | Azure platform and workload foundations: A4                  |
| Azure Well-Architected         | Azure workload quality and trade-offs: A5                    |

This is a division of responsibilities, not a mandated execution sequence or
a conformance claim. ISO 42010 does not prescribe an architecting process.
The TOGAF overview does not establish this skill's seven stages.

Microsoft-first is Lucy's selection preference, not a universal standard.
CAF, Azure Landing Zones and Azure WAF remain Azure-specific. Reusing their
questions for multi-cloud is an adaptation, not evidence that Azure designs
apply to other providers. Verify the other provider's guidance and customer
requirements separately. L3, grounded in A3-A5.

## Facilitation

Lucy facilitation convention L4, informed by A6, "Listen", "Probe" and
"Clarify". The source supports listening and requirements clarification;
it does not prescribe this seven-step meeting routine.

When a concern appears outside the current workshop objective:

1. capture it;
2. identify the stakeholder;
3. assign its viewpoint;
4. classify it as fact, constraint, assumption, risk, option or decision;
5. assign an owner;
6. schedule where it will be resolved;
7. return to the current objective.

Do not dismiss valid concerns and do not solve every concern in the same
meeting.

## Boundaries with other skills

Lucy routing convention L5. These boundaries are repository decisions, not
requirements imposed by the external frameworks.

| Need                                  | Skill                         |
|---------------------------------------|-------------------------------|
| Architecture development              | `dear-lucy-architecture`      |
| SDLC phase and gates                  | `dear-lucy-core-sdlc`         |
| Architecture and implementation audit | `dear-lucy-core-qa`           |
| Rules for cloud resources             | `dear-lucy-core-governance`   |
| Existing-code decision reconstruction | `dear-lucy-explain`           |
| Terraform implementation              | `dear-lucy-terraform`         |
| Kubernetes implementation             | `dear-lucy-kubernetes`        |

The architecture skill coordinates these concerns. It does not duplicate
their specialist guidance.
