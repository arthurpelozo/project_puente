# Puente: design

Version 0.2, 19 December 2026. Arthur Pelozo, with Fundación Kamanau (Chile) as intended host organization.

This is the design behind the prototype in this repository: the problem, what Puente does differently, the rules it keeps, the data it records, and the plan for the fellowship year. Statements about laws, court rulings and published standards cite a source in Section 15. Where an official text could not be read, the repository says `TODO(VERIFY)` instead of paraphrasing it. Choices that belong to Kamanau and the people Puente serves are listed as open decisions in Section 14 and are implemented as configurable defaults, marked provisional.

## 1. The problem

People in Chile and across Latin America are already harmed by AI systems and neurotechnology, and there is no trusted, secure way for them to report these incidents or for advocates to analyse them. That is the brief Fundación Kamanau gave the Mozilla Foundation for the 2027-2028 Fellowship [T2]. In its own announcement Kamanau describes a gap between what happens in the region and what reaches international platforms such as the OECD AI Incidents Monitor. It asks for tools and methods that make it possible to recognise these events, document them safely and bring them into existing repositories and new tracking efforts, and warns that harms to privacy and equality, and to children, adolescents and people in vulnerable situations, may be underrepresented as a result [T3].

The legal ground in Chile is unusually developed:

- **Constitutional neurorights.** Ley 21.383 (published 25 October 2021) amended article 19 N°1 of the Constitution so that scientific and technological development serves people and respects physical and psychological integrity, with specific protection of brain activity and the information derived from it [L1].
- **Girardi v. Emotiv.** On 9 August 2023 the Supreme Court (Third Chamber, rol 105.065-2023) upheld a protection action against Emotiv over its Insight EEG headset. It ordered the company to delete the claimant's brain data and asked the Instituto de Salud Pública and Customs to assess the device's marketing and data handling [L2, L3].
- **Data protection reform.** Ley 21.719 (December 2024) replaces Ley 19.628 and creates the Agencia de Protección de Datos Personales. Ley 21.855 changed its entry-into-force date (`TODO(VERIFY)`: the current date) [L4, L5].
- **Regional and global soft law.** The Inter-American Juridical Committee's Declaration of Principles on Neuroscience, Neurotechnologies and Human Rights (CJI/RES. 281, March 2023) treats neural data as highly sensitive personal data [L6]. UNESCO adopted its Recommendation on the Ethics of Neurotechnology in November 2025, covering neural data and data that can be used to infer mental states [L7].

**The insight Puente is built on.** The Girardi case reached the court because one person found out what had happened to his data and had lawyers. Most harm from neural and cognitive data is invisible to the person it happens to: nobody sees what a headset, an app or a camera inferred about their attention, emotions or intentions, or what was decided with that inference. Magee, Ienca and Farahany argue that mental privacy is put at risk as much by inferences from "cognitive biometrics" (eye tracking, heart rate, voice, facial expression) as by raw neural signals [N4]. A reporting tool that asks people to name the harm or the right that was violated will miss the cases Kamanau cares about most.

## 2. What Puente does differently

Any reporting platform needs a form, a database and a dashboard, and Puente has them in its plan. Whether the platform gets used, and whether what it produces holds up, depends on other things: whether people can recognise the harm at all, whom they trust with their story, what they get back, who decides the categories, and whether a lawyer, a regulator or the OECD can work with the result. Puente is designed around those questions.

**It starts from what a person can see.** The harm usually sits in an inference the person never sees. A headband turns EEG into an "attention" score, the score reaches a teacher or an employer, and a decision follows. Puente's intake asks only about observations (what the person used, what they were told, what changed afterwards), and the record rebuilds the chain from signal to derived features, inferred state and use, noting at each step whether the person was told (Section 6.2). Trained reviewers do the classification. A reporter who only knew that "the school's camera said my son was distracted" ends up with a case a lawyer can read layer by layer.

**The reporter keeps control.** There is no account. Contact details are optional and sealed in a separate vault that the web server can write to but cannot open. A receipt code lets the person follow the case, add information and withdraw consent. Consent is asked purpose by purpose (contact, statistics, sharing with a partner organization, international export, litigation) and can be revoked at any time. Reporting should also give the person something back: the record already notes what each vendor disclosed and claimed about its data flows, and in the fellowship year Puente can turn that into help for asking the company what it holds and inferred about them, if Kamanau's lawyers confirm the legal route (decision D10).

**Its evidence is built to hold up.** Kamanau litigates, and a platform that published allegations as facts would put that work at risk. Every case carries an evidence tier from T0 (received) to T5 (resolved by an authority). Each change is logged with a justification, a lawyer approves every move to T3 or above, and no product or company is named in any public output before T3 and a right of reply. The review steps follow the Berkeley Protocol on Digital Open Source Investigations [M3]. Public numbers are counts within documented cases, published with the reasons they cannot be read as prevalence [M1].

**Its promises can be checked.** Puente makes eight promises to the people who report (Section 3.1). Each one gets tests that enforce it, every test run prints which promises are covered (two of eight today; the others arrive with the code they constrain), and continuous integration fails when a promise due at the current build stage has no passing test. An organization deciding whether to recommend Puente, or a security reviewer, can read the test instead of a privacy policy. The same reasoning shapes deployment: there is no central database of reporters. Each organization runs its own instance and holds its own vault key, and what moves between organizations is a de-identified, consented record (Section 11).

**Its format can be adopted by others.** The Puente Incident Record is a JSON Schema under CC BY 4.0 (provisionally, decision D6), with a validator, generated documentation and valid and invalid examples. Every field states whether it may ever be published, and every consent names its purpose, so the terms under which a person shared a case travel with the record. (Mozilla's RFP asks for "a data format that carries a community's terms with its neural, biometric or movement data wherever it goes" [T2].) Each of the 29 criteria of the OECD common reporting framework is mapped, partly mapped or listed as a gap with the reason, so that cases from the region can reach the OECD AI Incidents Monitor when it opens to submissions, as the OECD paper recommends [I1, pp. 10, 11 and 19].

**It reaches people through those they already trust.** A child, a worker who depends on the employer that harmed them, or a patient will rarely report to a website they have never heard of. Children and adolescents matter most here: Kamanau warns that harms to them may be underrepresented [T3], and they are the least able to report on their own. That is why the intermediary route, the `minor` flag, the school setting and the safeguarding decision (D4) are in the first version of the design, and why one of the example records describes a school platform that flags students as distracted. The intake has an intermediary route from the start (a parent, a teacher, a legal clinic, a union or a community organization reporting with or for someone), and the pilot runs through two or three such organizations chosen with Kamanau. The categories belong to the people they describe: every harm and rights list in this repository is marked as a draft and stays a draft until Kamanau and a community panel settle it (decision D2), following design justice practice [M6].

Read against the RFP's questions: the reporter's control over their own case answers *agency*; an open format, mapped to the international one and usable by any organization, answers *commons*; and corroborated cases with a right of reply, readable by the data protection agency, by courts and by schools or employers before they buy a monitoring product, give the market a cost for undisclosed inference that it does not have today, which is the RFP's question on *economic conditions*.

## 3. Commitments

### 3.1 Hard rules

These are promises to reporters. Each is enforced in code and checked by tests marked `@pytest.mark.hard_rule("Hn")`.

| # | Rule | How it is enforced | Tests due in phase |
|---|------|--------------------|---|
| H1 | Identity and contact data never sit in the same table or database role as case content. | Separate `vault` schema and database role; sealed-box encryption; a test that the `cases` role cannot select from `vault`. The record format has no field for contact or identity data. | 2 |
| H2 | Report content is never sent to a third-party service (no external AI APIs, analytics, fonts, CDNs or error trackers). | No outbound HTTP client in the app; CSP `default-src 'self'`; a CI scan for third-party domains in shipped code; a test that templates load only local assets. | 0 |
| H3 | The server does not log IP addresses or user agents on intake routes. | The request loses client address and fingerprint headers before any application code runs; a logging filter behind it; a test against a real uvicorn server and the built image. | 0 |
| H4 | No product or company is shown as linked to a harm in any public output unless the case is at tier T3 or above and has passed a right-of-reply check. | Export functions filter by tier and by the `x-puente-visibility` annotation of each field. | 5 |
| H5 | Public outputs contain aggregates only, with cells below k = 5 suppressed, plus complementary suppression so that totals cannot reveal them. | Suppression module with property-based tests. | 5 |
| H6 | Any use of a report beyond review needs a recorded, purpose-specific consent that the reporter can revoke with the receipt code. | Consent ledger; exports check consent. | 2 |
| H7 | Uploaded files lose their metadata (EXIF, GPS, document author) before storage and are stored encrypted. | Sanitizer with fixtures that carry GPS EXIF; a test asserts removal. | 3 |
| H8 | Counts are never labelled as prevalence or incidence in the interface, exports or reports. | Report templates include a fixed methodology notice; a test checks for it. | 5 |

### 3.2 Principles

**P1. Report observations, not inferences.** The intake asks what the person saw, used, was told and experienced. Reviewers map that to data layers, harm types and rights [N4, L2].

**P2. Evidence has stages, and the stage is always visible.** Every case carries an evidence tier (Section 5.3), following the verification discipline of the Berkeley Protocol (identification, preservation, verification, analysis) [M3].

**P3. Privacy by architecture.** Data minimisation, separation of identity from content, encryption with keys the web server does not hold, retention limits. Anonymised releases follow k-anonymity [M4] with suppression. Differential privacy [M5] is documented as a later option.

**P4. The reporter keeps agency.** Receipt code, status view, granular consent, withdrawal. The taxonomy, consent rules and publication rules are drafted with affected people and partner organizations [M6].

**P5. Bridges, not a new silo.** The format maps to the OECD common reporting framework [I1] and is informed by the AI Incident Database [I3], the CSET AI Harm Framework [I5] and the sociotechnical harms taxonomy of Shelby et al. [I4]. Turri and Dzombak show how inconsistent incident documentation is today [I6]; Puente should reduce that inconsistency.

**P6. Honest numbers.** Spontaneous reporting systems capture a small and biased fraction of events; in pharmacovigilance the median under-reporting rate exceeds 90% [M1]. Report counts measure who can report as much as what happened. Multiple systems estimation needs several overlapping, well-understood lists and strong assumptions [M2], so Puente reports counts within documented cases, with intervals for proportions and an explicit notice, and does not estimate prevalence.

**P7. Reuse before building.** HURIDOCS' Uwazi is a mature open-source human rights documentation database [T1]. A decision record will compare deploying Uwazi with building Puente, and Puente should offer an export Uwazi can import. The likely reason for a separate build is the combination Uwazi does not target (anonymous intake with receipt codes, a sealed identity vault, a tiered evidence workflow, the neural data format and the OECD mapping). If that reason does not hold up, the record will say so.

**P8. No central database of reporters.** Each organization that runs Puente holds its own vault key. Records cross organizational lines only de-identified and under a recorded consent (Section 11).

**P9. Reporting gives something back.** The reporter gets a receipt, a status trail and control over further uses, and, if decision D10 allows it, help asking the vendor about their own data.

## 4. People and roles

| Role | Who | Can do | Cannot do |
|------|-----|--------|-----------|
| Reporter | Affected person | Submit, view status, add information, manage consent with the receipt code | See other reports |
| Intermediary | Parent, teacher, legal clinic, union or community organization reporting for someone | Same as reporter, stating the relationship | Submit the identity of a minor outside the safeguarding flow (decision D4) |
| Reviewer | Kamanau or partner staff | Triage, request information, annotate, propose tier changes | Read the vault, publish |
| Lawyer | Kamanau legal team | Approve tier changes to T3 and above; open the vault for one case with a logged reason (needs the vault key) | Bulk export identities |
| Analyst | Researcher or partner | Run aggregate reports | See case text or identities |
| Admin | System operator | Manage accounts, keys and retention jobs | Read cases without a reviewer role |

## 5. Domain model

### 5.1 Entities

- **Submission**: the raw intake as the reporter wrote it (free text and structured answers), immutable once submitted. Additions create `SubmissionAddendum` records.
- **Case**: the reviewed unit. One case can group several submissions. Holds the classification, tier, products and review history.
- **ReceiptCredential**: a random diceware-style passphrase shown once to the reporter; only an Argon2id hash is stored.
- **ContactRecord** (vault): optional contact details, encrypted with the organization's public key (libsodium sealed box), stored in the `vault` schema.
- **Consent**: purpose-specific, timestamped, revocable. Purposes: `review` (implied by submission), `contact`, `aggregate_statistics`, `share_with_partner_org`, `international_export`, `litigation_use`.
- **Evidence**: an attachment, or a reviewer note pointing to an external source. Attachments are sanitized and encrypted.
- **Product** and **Organization**: the system or device involved, its developer and its deployer.
- **TierTransition**: from, to, actor, timestamp, justification, evidence references. Append-only.
- **AuditEvent**: every read of a case, vault access and export. Append-only.
- **ExportRecord**: what left the system, to whom, under which consents.

### 5.2 Classification (by reviewers, never asked of reporters)

- **Technology type**: consumer neurotechnology, clinical neurotechnology, cognitive biometrics (eye tracking, affect from face or voice, physiological signals), AI decision system, generative AI, recommender or profiling system, surveillance or biometric identification, other.
- **Neural and cognitive data extension** (Section 6.2).
- **Harm types**: drafted from Shelby et al. [I4] (representational, allocative, quality of service, interpersonal, social system) and the CSET harm framework [I5]; the final list is decision D2.
- **Rights potentially involved**: codes for the Chilean Constitution, article 19 (N°1 physical and psychological integrity, including the 2021 neurorights clause; N°2 equality; N°4 private life), and for the American Convention on Human Rights. Article texts carry `TODO(VERIFY)` until read from an official source.
- **Affected group flags**: minor, disability, Indigenous person, migrant, worker, patient, student, other. Optional, assigned by reviewers, never required from the reporter.
- **Setting**: school, workplace, health, consumer, public space, online platform, state service.

### 5.3 Evidence tiers

| Tier | Name | Entry condition |
|------|------|-----------------|
| T0 | Received | Submission stored |
| T1 | In scope | A reviewer confirms it plausibly involves AI or neurotechnology and a possible harm |
| T2 | Documented | Supporting material exists (screenshots, contracts, messages, device logs, policy text) and has been reviewed |
| T3 | Corroborated | Independent support (a second unrelated report, a public source, a vendor statement or an expert assessment), approved by a lawyer |
| T4 | Formal action | A complaint filed with an authority, litigation, or an official investigation is known |
| T5 | Resolved by an authority | Court decision, regulator finding or vendor acknowledgement |

Terminal states: `out_of_scope`, `duplicate` (linked to the case it duplicates), `withdrawn`, `insufficient_information`. A state machine validates transitions; moving back is allowed with a justification.

## 6. Data format: Puente Incident Record v0.1

JSON Schema (draft 2020-12) in [`schema/`](../schema/README.md), versioned with semantic versioning and licensed CC BY 4.0. The documentation in `schema/README.md` is generated from the schema and the code lists, and a test fails when it is out of date.

### 6.1 Core record

`id`, `schema_version`, `created_at`, `country` (ISO 3166-1), `region` (optional, ISO 3166-2), `occurred_on` (partial dates allowed), `setting`, `technology_type`, `ai_involvement`, `products[]`, `organizations[]` (roles: developer, deployer, seller and others), `harm_types[]`, `rights[]`, `affected_groups[]`, `public_sources[]`, `evidence_tier`, `tier_history[]`, `title_public` and `summary_public` (written by a reviewer, de-identified), `duplicate_of`, and an `internal_only` block that never leaves the system. Every field carries `x-puente-visibility`: `public` (may appear in aggregate outputs), `restricted` (names a product, organization or source, so H4 applies) or `internal`.

### 6.2 Neural and cognitive data extension (`x-puente-neuro`)

Each data flow in a case is described as a chain:

| Layer | Field | Examples |
|-------|-------|----------|
| L1 Signal | `signal_modality` | EEG, fNIRS, EMG, eye tracking, heart rate and HRV, electrodermal activity, voice, facial video, keystroke dynamics |
| L2 Derived features | `derived_features` | band power, blink rate, gaze fixations, facial action units |
| L3 Inferred state | `inferred_states` | attention, fatigue, stress, emotion, engagement, cognitive load, intent, preference, neurological or psychiatric condition |
| L4 Decision or use | `downstream_uses` | score shown to an employer or a school, ad targeting, insurance pricing, content ranking, sale to third parties, model training |

Each flow also records `disclosed_to_person` (per layer: yes, no or unknown), `consent_basis_claimed_by_vendor`, `retention_known`, `third_party_recipients` and `inference_validity_concern` (written by an expert reviewer, for claims such as "measures focus" that may rest on weak science).

The Inter-American Principles treat neural data as highly sensitive and call for limits on decoding [L6]; UNESCO extends the concern to data that can be used to infer mental states [L7]; Magee et al. place much of the risk at L3 and L4 and in non-neural cognitive biometrics [N4]; and the Neurorights Foundation found that 29 of 30 consumer neurotechnology companies' policies appeared to give the company access to users' neural data [N5].

### 6.3 Mappings

- `mappings/oecd_crf.yaml` maps each of the 29 criteria of the OECD common reporting framework [I1], transcribed with page references in [`docs/standards/oecd-crf-criteria.md`](standards/oecd-crf-criteria.md). Today 8 criteria are mapped, 6 partly mapped, 1 withheld, 1 not applicable and 13 not yet mapped, each with its reason.
- `mappings/aiid.yaml` (planned): the AI Incident Database [I3], checked against its current public data snapshot documentation.
- `mappings/uwazi.yaml` (planned): an export template that Uwazi can import.

## 7. Intake flow

Spanish first, built for phones, works without JavaScript, written for a sixth-grade reading level, no account, and progress saved on the device only if the person asks for it. Target: under ten minutes.

1. **Bienvenida**: what Puente is, who reads reports (Kamanau), what happens next, what will never happen (publication of identity). An emergency notice with Chilean numbers for urgent danger (`TODO(VERIFY)`: the numbers, from an official source).
2. **¿Quién reporta?** Me pasó a mí, or reporto por otra persona (with the relationship).
3. **¿Qué usabas o qué te usaron?** Product or service name if known; a type picker with pictures (headband, app, camera, chatbot, online form, school or work software); where it happened.
4. **¿Qué pasó?** Free text with prompts: what you noticed, when, what you were told, what changed afterwards.
5. **Observations** (all optional): it measured something about my body or brain; it told me how I felt or how focused I was; someone else saw results about me; a decision was made about me; I could not delete or get my data; I was not told it was recording; something about me was shared or sold; it treated me differently from others.
6. **Effects**: money, work or school consequences, health or emotional impact, none yet, prefer not to say.
7. **Evidence**: optional uploads, with a warning that metadata will be removed and advice not to upload other people's private data.
8. **Contact and consent**: anonymous by default. Optional contact (encrypted). One consent toggle per purpose, each explained in plain words.
9. **Recibo**: the receipt passphrase, shown once, with instructions to write it down. No email by default.

Whether minors can report directly, and what may be collected about them, is decision D4.

## 8. Review workflow

A queue sorted by age and risk flags. The case page shows the submission exactly as written, never edited, beside the reviewer's structured classification. Actions: mark in scope, merge duplicates, request more information (shown on the reporter's status page), add an evidence note, propose a tier change with a justification, approve (a lawyer, for T3 and above), log the right of reply (date contacted, response), close. Vault access needs the lawyer role, a written reason and the private key; each access is logged and appears on the case timeline.

Language-model assistance is a later option and stays optional. If Kamanau wants it, an open-weight model running on Puente's own server would only help organize reports internally (for example, suggesting tags with the supporting excerpt); a person reviews every decision, acceptance rates are logged, and no text leaves the server (H2).

## 9. Analysis and outputs

- **Aggregate report**: counts by technology type, setting, harm type, tier and month within documented cases (T2 and above by default), proportions with Wilson score intervals, small-cell suppression (H5), and a fixed methodology notice: who can report, through which channels, why counts are not prevalence, and which groups are likely missing.
- **Public dataset**: none in the prototype. Aggregates only.
- **OECD export**: corroborated cases with `international_export` consent, mapped through `mappings/oecd_crf.yaml`, with a sidecar file that lists unmapped or uncertain fields.
- **Research notebook**: reproducible exploration on synthetic data only, documenting future methods such as capture-recapture across Kamanau's intake, court records and the press, with the assumptions spelled out [M2].

### 9.1 Synthetic cases

Fifteen to twenty fictional cases in Spanish, written as a reporter would write them (short, partial, sometimes confused), each with a reviewer classification and a target tier, and fictional product and company names only. They cover a consumer EEG headband whose app keeps recordings after account deletion; a school platform that flags students as distracted from webcam eye tracking, reported by a parent; a workplace focus headset whose scores reach a supervisor; a mental health chatbot that shares conversation data with advertisers; emotion recognition in a recorded job interview; facial recognition misidentifying a person at a stadium or shopping centre; an automated eligibility decision in a state benefit with no explanation; a sexualized deepfake of an adolescent (out of scope for publication, routed under D4, no images); a neurofeedback app for children with unsupported claims; and duplicates, an out-of-scope report, an insufficient-information report and a withdrawn report, so that the workflow and the suppression logic are exercised. The example records in `schema/examples/` already follow these rules.

## 10. Architecture and stack

A small human rights organization has to be able to host and maintain Puente, reporters use low-bandwidth phones, and nothing at runtime may depend on a third party.

| Concern | Choice | Why |
|---------|--------|-----|
| Language | Python 3.12 | Strong data tooling; one language for the app and the analysis |
| Packaging | uv, `pyproject.toml` | Reproducible lockfile |
| Web | FastAPI, Jinja2 templates, htmx (vendored) | Server-rendered, works without JavaScript, small attack surface |
| CSS | One hand-written stylesheet | No CDN, accessible defaults |
| Database | PostgreSQL 16; schemas `cases` and `vault` with separate roles | Enforces H1 in the database itself |
| ORM and migrations | SQLAlchemy 2, Alembic | Standard |
| Validation | Pydantic v2 and `jsonschema` against `schema/*.json` | The schema is the contract |
| Crypto | PyNaCl (libsodium sealed boxes) for the vault and attachments; Argon2id for receipt codes and staff passwords | The server can write to the vault but cannot read it without the private key |
| Staff auth | Sessions and TOTP | No external identity provider |
| i18n | Babel and gettext; `es_CL` source, `en` and `pt_BR` catalogs | Spanish first |
| Files | Pillow with explicit EXIF removal; pikepdf for PDF metadata | H7 |
| Tests | pytest, hypothesis, Playwright for the end-to-end flows | Every hard rule has tests |
| Quality | ruff, strict mypy, bandit, pip-audit | CI gates |
| Run | Docker Compose; Caddy for TLS in a demo | One-command start |

Each dependency has a line in [`docs/adr/dependencies.md`](adr/dependencies.md) with the reason and the alternative that was rejected.

## 11. Growing beyond Chile

Kamanau's brief starts in Chile and asks for something "designed to grow across Latin America" [T2]. Puente grows by sharing a format, so that no single server ever holds the region's reporters.

Every organization that adopts Puente runs its own instance with Docker Compose and keeps its own vault key (decision D3 covers how). Reports, contact details and attachments stay with the organization the person chose to trust. What is shared is the record format, the code lists and the mappings, all openly licensed and versioned. A case moves to a partner organization or to an international repository only as a record whose `internal_only` block has been removed, whose `restricted` fields follow H4, and for which the reporter gave the matching consent (`share_with_partner_org` or `international_export`).

Adapting Puente to another country is mostly data and language work. Rights codes live in one file per jurisdiction (`taxonomy/rights_cl.yaml` today, with `taxonomy/rights_iachr.yaml` for the American Convention), so Brazil or Mexico means writing and verifying a new file with a local partner. The interface strings are Spanish at the source and the Portuguese catalog is already prepared. Changes to the shared format and the code lists go through a public proposal that Kamanau and the partner organizations review, under the governance agreement drafted in the first quarter of the fellowship.

## 12. Build plan

The prototype in this repository was built in phases, each ending with tests green and a written review.

**Built.** Phase 0 (the base) and Phase 1 (the format). The web app serves a Spanish page under a Content Security Policy that only allows Puente's own origin; intake routes lose client addresses and fingerprint headers before any code runs; the database has separate `cases` and `vault` schemas closed to `PUBLIC`; CI runs lint, strict types, tests against PostgreSQL, a third-party scan, a dependency audit and a smoke test of the built image. Phase 1 added the record format and its neural extension, valid and invalid examples, the draft code lists, the OECD transcription and mapping, the validator and the generated documentation. Rules H2 and H3 have passing tests.

**Next**, in this order, each with its acceptance test:

| Phase | Scope | Done when |
|---|---|---|
| 2 | Domain, database and vault: models, tier state machine, consent ledger, tables in two schemas with two roles, sealed-box vault, receipt codes, audit log, synthetic cases | Tests prove H1 (the cases role cannot read the vault) and H6; invalid tier moves are rejected; decryption fails without the private key; all synthetic cases load |
| 3 | Intake and status: the flow of Section 7, uploads sanitized and encrypted, receipt and status pages with consent management | A person completes a report on a phone viewport in under ten steps; H3 and H7 tests pass; accessibility audit of 90 or more on intake pages |
| 4 | Review: staff accounts with TOTP and roles, queue, case page, classification including the neural extension, tier changes with lawyer approval, right of reply, vault access with a reason | A synthetic case moves from T0 to T3 with the right roles; other roles are refused; every action is in the audit log |
| 5 | Exports and analysis: record export, OECD export with the unmapped-field sidecar, AIID mapping, aggregate report | H4, H5, H6 and H8 tests pass; property tests show no suppressed cell can be recovered from totals |
| 6 | Hardening and demo: threat model, privacy and methodology notes, review guide, decision records, public demo with synthetic data | Someone new to the project runs it from the README in under 15 minutes; the demo works on a phone |

## 13. Fellowship year (June 2027 to May 2028)

The quarters follow the plan submitted with the application. Each one ends with a test of done that someone other than the author can check.

| Quarter | Work | Done when |
|---|---|---|
| Q1, Jun to Aug 2027 | Define the reporting process, user needs, consent rules and evidence categories with Kamanau and a community panel. Format v0.2, including the distinction between neural signals, processed data and inferred mental states. Threat model | Kamanau and the panel approve the categories and the consent rules |
| Q2, Sep to Nov 2027 | The first open-source version of the Spanish reporting interface and of Kamanau's review workflow (phases 2 to 4), tested on historical and synthetic cases. MozFest | A synthetic report goes from a phone to tier T3 in Kamanau's review, with a right of reply on record |
| Q3, Dec 2027 to Feb 2028 | A limited pilot with two or three Chilean partner organizations (schools and university clinics join in March because of the summer break), looking at usability, reporting barriers and the quality of what is collected. An external security review | Real reports pass through every tier, and the security findings are fixed |
| Q4, Mar to May 2028 | Format and platform v1.0, with the exports of phase 5. The aggregate report. A written verification process. An assessment of whether selected cases can go to international monitoring (decision D9) | An organization outside Kamanau can run Puente from the documentation |

**After the fellowship.** The next door is a youth-led inquiry. Arthur Pelozo is a member of UNICEF Generation Unlimited's Global Young People's Action Team for 2026-2028 and plans to take the questions behind Puente to young people in other countries: do they meet the same algorithmic profiling, automated decisions and inferences from sensitive data, and the same lack of anywhere to report them? If the evidence says yes, Puente can be adapted with youth organizations and public-interest partners there, on the same open format (Section 11).

## 14. Open decisions

These are not resolved in code. Where the prototype needs a value, it uses a configurable default marked provisional.

- **D1** Scope of the pilot: consumer neurotechnology and cognitive biometrics only, or all AI harms. (Recommendation: neural and cognitive data first, AI decision systems second.)
- **D2** Harm taxonomy and rights codes: the final lists, with Kamanau and a community panel.
- **D3** Who holds the vault private key, how it is stored (an offline device, split between two people) and how it is recovered.
- **D4** Minors: whether they can report directly, what may be collected, who is notified.
- **D5** Retention periods per data category, and the legal basis under Ley 19.628 and Ley 21.719.
- **D6** Licences: MPL-2.0 for code and CC BY 4.0 for the schema and documentation, or alternatives (AGPL, CC0).
- **D7** Hosting jurisdiction and provider for the pilot.
- **D8** The right-of-reply procedure before any product is named in public.
- **D9** Whether and how to send cases to the OECD or the AI Incident Database, and what consent wording covers it.
- **D10** Whether Puente helps reporters ask a vendor what data it holds and inferred about them, on which legal basis, and with what wording.

## 15. References

Academic references were resolved against OpenAlex on 19 December 2026. Legal and institutional sources were checked on official or primary sites the same day, except where the repository says `TODO(VERIFY)`.

### Legal and policy

- **[L1]** Ley N° 21.383, modifica la Carta Fundamental para establecer el desarrollo científico y tecnológico al servicio de las personas. Diario Oficial, 25 Oct 2021. https://www.bcn.cl/leychile/navegar?idNorma=1166983
- **[L2]** Corte Suprema de Chile, Tercera Sala, Girardi con Emotiv Inc., rol 105.065-2023, 9 Aug 2023. Press note: https://www.pjud.cl/prensa-y-comunicaciones/noticias-del-poder-judicial/96951
- **[L3]** Rodríguez Astudillo, N. (2024). Tratamiento de los neurodatos en Chile: análisis de jurisprudencia de la Corte Suprema de Chile. *Bioderecho.es*, 19. https://doi.org/10.6018/bioderecho.621281
- **[L4]** Ley N° 21.719, regula la protección y el tratamiento de los datos personales y crea la Agencia de Protección de Datos Personales (Dec 2024). https://www.bcn.cl/leychile/navegar?idNorma=1209272
- **[L5]** Ley N° 21.855, modifica la Ley N° 21.719 (entry-into-force date, Agency council). https://www.bcn.cl/leychile/navegar?idLey=21855
- **[L6]** Comité Jurídico Interamericano (2023). Declaración de Principios Interamericanos en materia de Neurociencias, Neurotecnologías y Derechos Humanos, CJI/RES. 281 (CII-O/23) corr.1. https://www.oas.org/es/sla/cji/docs/cji-res_281_cii-o-23_corr1_esp.pdf
- **[L7]** UNESCO (2025). Recommendation on the Ethics of Neurotechnology, adopted November 2025. https://www.unesco.org/en/ethics-neurotech

### Incident reporting and harm taxonomies

- **[I1]** OECD (2025). Towards a common reporting framework for AI incidents. OECD Artificial Intelligence Papers No. 34. https://doi.org/10.1787/f326d4ac-en
- **[I2]** OECD AI Incidents and Hazards Monitor (AIM). https://oecd.ai/en/incidents
- **[I3]** McGregor, S. (2021). Preventing Repeated Real World AI Failures by Cataloging Incidents: The AI Incident Database. *Proceedings of the AAAI Conference on Artificial Intelligence*, 35(17). https://doi.org/10.1609/aaai.v35i17.17817
- **[I4]** Shelby, R., Rismani, S., Henne, K., et al. (2023). Sociotechnical Harms of Algorithmic Systems: Scoping a Taxonomy for Harm Reduction. *AIES '23*. https://doi.org/10.1145/3600211.3604673
- **[I5]** Hoffmann, M., & Frase, H. (2023). Adding Structure to AI Harm: An Introduction to CSET's AI Harm Framework. Center for Security and Emerging Technology. https://doi.org/10.51593/20230022
- **[I6]** Turri, V., & Dzombak, R. (2023). Why We Need to Know More: Exploring the State of AI Incident Documentation Practices. *AIES '23*. https://doi.org/10.1145/3600211.3604700
- **[I7]** Wei, M., & Zhou, Z. (2023). AI Ethics Issues in Real World: Evidence from AI Incident Database. *HICSS-56*. https://doi.org/10.24251/hicss.2023.602
- **[I8]** Raji, I. D., Xu, P., Honigsberg, C., & Ho, D. E. (2022). Outsider Oversight: Designing a Third Party Audit Ecosystem for AI Governance. *AIES '22*. https://doi.org/10.1145/3514094.3534181

### Neuroscience, neurotechnology and mental privacy

- **[N1]** Ienca, M., & Andorno, R. (2017). Towards new human rights in the age of neuroscience and neurotechnology. *Life Sciences, Society and Policy*, 13, 5. https://doi.org/10.1186/s40504-017-0050-1
- **[N2]** Yuste, R., Goering, S., et al. (2017). Four ethical priorities for neurotechnologies and AI. *Nature*, 551, 159-163. https://doi.org/10.1038/551159a
- **[N3]** Ligthart, S., Ienca, M., Meynen, G., et al. (2023). Minding Rights: Mapping Ethical and Legal Foundations of 'Neurorights'. *Cambridge Quarterly of Healthcare Ethics*. https://doi.org/10.1017/s0963180123000245
- **[N4]** Magee, P., Ienca, M., & Farahany, N. (2024). Beyond neural data: Cognitive biometrics and mental privacy. *Neuron*, 112. https://doi.org/10.1016/j.neuron.2024.09.004
- **[N5]** Genser, J., Damianos, S., & Yuste, R. (2024). Safeguarding Brain Data: Assessing the Privacy Practices of Consumer Neurotechnology Companies. Neurorights Foundation. https://www.neurorightsfoundation.org/reports

### Methods: verification, statistics, privacy, design

- **[M1]** Hazell, L., & Shakir, S. A. W. (2006). Under-Reporting of Adverse Drug Reactions: A Systematic Review. *Drug Safety*, 29(5), 385-396. https://doi.org/10.2165/00002018-200629050-00003
- **[M2]** Lum, K., Price, M. E., & Banks, D. (2013). Applications of Multiple Systems Estimation in Human Rights Research. *The American Statistician*, 67(4). https://doi.org/10.1080/00031305.2013.821093
- **[M3]** OHCHR & Human Rights Center, UC Berkeley (2022). Berkeley Protocol on Digital Open Source Investigations. HR/PUB/20/2. https://digitallibrary.un.org/record/3973652
- **[M4]** Sweeney, L. (2002). k-Anonymity: A Model for Protecting Privacy. *International Journal of Uncertainty, Fuzziness and Knowledge-Based Systems*, 10(5). https://doi.org/10.1142/s0218488502001648
- **[M5]** Dwork, C., & Roth, A. (2014). The Algorithmic Foundations of Differential Privacy. *Foundations and Trends in Theoretical Computer Science*, 9(3-4). https://doi.org/10.1561/0400000042
- **[M6]** Costanza-Chock, S. (2020). *Design Justice: Community-Led Practices to Build the Worlds We Need*. MIT Press. https://doi.org/10.7551/mitpress/12255.001.0001
- **[M7]** Shostack, A. (2014). *Threat Modeling: Designing for Security*. Wiley.

### Tools and calls

- **[T1]** HURIDOCS. Uwazi: open-source human rights documentation database. https://uwazi.io and https://github.com/huridocs/uwazi
- **[T2]** Mozilla Foundation (2026). 2027-2028 Fellowship Request for Proposals. https://assets.mofoprod.net/network/documents/PUBLIC_2027_2028_Fellowship_RFP-3.pdf
- **[T3]** Fundación Kamanau (22 October 2026). Latinoamérica necesita un sistema de reporte de incidentes de inteligencia artificial y neurotecnologías. https://kamanau.org/kamanau-organizacion-anfitriona-fellowship-fundacion-mozilla-2027-2028/
