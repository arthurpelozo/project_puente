# OECD common reporting framework for AI incidents: the 29 criteria

Transcribed from OECD (2025), *Towards a common reporting framework for AI incidents*, OECD Artificial Intelligence Papers No. 34, OECD Publishing, Paris, <https://doi.org/10.1787/f326d4ac-en>. Read on 19 December 2026 from the PDF at <https://www.oecd.org/content/dam/oecd/en/publications/reports/2025/02/towards-a-common-reporting-framework-for-ai-incidents_8c488fdb/f326d4ac-en.pdf> (27 pages, SHA-256 `e8c1a12dd0f69b56641a83c96a728e378732966b517cc48672b3f424de67f3d1`). In this PDF the printed page numbers and the PDF page numbers coincide.

The criteria appear twice in the paper: Table 2.2 (pp. 17 and 18) lists names and sub-criteria, and Table B.1 in Annex B (pp. 23 and 24) adds the dimension and the answer format. The two tables agree on names and sub-criteria. The table below follows Table B.1. Criterion names and sub-criteria are copied as printed, including the paper's citation markers such as `(OECD[1])`; the asterisk that marks a mandatory criterion is moved to its own column. The paper marks recurrent criteria (those found in at least three of the four frameworks it analysed) in italics; that is the Recurrent column. The counts match the paper's text on p. 15: seven mandatory criteria, ten recurrent and nineteen complementary.

`mappings/oecd_crf.yaml` maps each criterion to Puente fields. `tests/unit/test_oecd_mapping.py` parses this table, so keep its layout.

| # | Dimension | Criterion | Answer format | Sub-criteria | Mandatory | Recurrent | Pages |
|---|---|---|---|---|---|---|---|
| 1 | Incident metadata | Title | Open text | N/A | yes | yes | 17; 23 |
| 2 | Incident metadata | Description of the incident | Open text | N/A | yes | yes | 17; 23 |
| 3 | Incident metadata | How is the AI system(s) related to the incident | Multi-selection with open text | Direct cause; contributing factor; failure to act; overreliance and intentional misuse; human error; failure to comply with legal frameworks; other (specify for all) (Annex C) | yes | no | 17; 23 |
| 4 | Incident metadata | Submitter information (role, affiliation, etc.) | Open text and multi-selection | Role; email; affiliation; stakeholder group or source type; relation to the incident: “I represent a government or regulatory body”, "I work or am affiliated to a public interest body or NGO", “I work in or am affiliated to the organisation that developed or provided the related AI system”, “I am a user of the related AI system”, “I am an affected stakeholder”, “None of the above, but have partial or substantial knowledge of the incident (e.g. first-hand knowledge, research etc.)”, “Other (specify)” | yes | no | 17; 23 |
| 5 | Incident metadata | Date of first known occurrence | Date | N/A | no | yes | 17; 23 |
| 6 | Incident metadata | Country(ies) where incident occurred | Multi-selection | List of countries | no | yes | 17; 23 |
| 7 | Incident metadata | Supporting material(s) about the incident | Open text, URLs and upload button | N/A | yes | yes | 17; 23 |
| 8 | Incident metadata | Name and version of the AI system(s)/product(s) | Open text | N/A | no | no | 17; 23 |
| 9 | Incident metadata | Organisation(s) that developed and/or deployed the AI system | Open text | N/A | no | no | 17; 23 |
| 10 | Harm details | Severity | Multi-selection | Hazard; serious hazard; incident; serious incident; disaster; other (specify) (OECD[1]) | yes | yes | 17; 23 |
| 11 | Harm details | Harm type | Multi-selection | Physical; psychological; reputational; economic/property; environmental; public interest/critical infrastructure; human or fundamental rights; other (specify) (OECD[1]) | yes | yes | 17; 23 |
| 12 | Harm details | If applicable, quantification of harm | Multi-selection | Economic losses; death; injury; number of affected stakeholders; compensation; other (specify) | no | no | 17; 23 |
| 13 | Harm details | Incident linked to use of AI system(s) in unintended/wrongful way (and how) | Checkbox | If selected, please specify (short answer, limited characters) | no | no | 17; 24 |
| 14 | People & planet | Affected stakeholder(s) | Multi-selection | Consumer; children; workers; trade unions; business; government; civil society; general public; other (specify) (OECD[4]) | no | yes | 17; 24 |
| 15 | People & planet | Adverse impacts on human rights or fundamental rights | Checkbox | If selected, please specify (short answer, limited characters) | no | no | 17; 24 |
| 16 | People & planet | Associated AI Principles | Multi-selection | Accountability; fairness; inclusive growth; privacy; data governance; respect of human rights; robustness; digital security; safety; environmental sustainability; transparency; explainability; democracy; human autonomy (OECD[7]) | no | yes | 17; 24 |
| 17 | Economic context | Industry(ies) | Multi-selection | Classification from the International Standard Industrial Classification of All Economic Activities (ISIC) (ILOSTAT[8]) | no | yes | 17; 24 |
| 18 | Economic context | Business function(s) where the AI incident occurred | Multi-selection | Human resource management; sales; ICT management and information security; marketing and advertisement; logistics; citizen/customer service; procurement; maintenance; accounting; monitoring and quality control; production; planning and budgeting; research and development; compliance and justice; other (specify) (OECD[4]) | no | no | 17; 24 |
| 19 | Economic context | Incident linked to the functioning of critical functions/infrastructure | Checkbox | Energy, including oil and gas; water supply and wastewater management; healthcare and public health; transportation and logistics; telecommunications and ICT infrastructure; food and agriculture; financial services; public safety and emergency services; government operations and public administration, including electoral systems; manufacturing and industry; education and research; housing and urban infrastructure; public utilities and environmental protection; supply chain and distribution networks; national defense and border security; other (specify). (CISA[9]; EU[10]) | no | no | 18; 24 |
| 20 | Economic context | Breadth of deployment | Single choice | Pilot project (e.g. team/small group); narrow deployment (e.g. company/city); broad deployment (e.g. sector/country); widespread deployment (e.g. sectors/countries); other (specify) (OECD[4]) | no | no | 18; 24 |
| 21 | Data & input | Incident linked to the training data of AI system(s) (and how) | Checkbox | If selected, please specify (short answer, limited characters) | no | no | 18; 24 |
| 22 | AI model | Incident linked to the AI model (and how) | Checkbox | If selected, please specify (short answer, limited characters) | no | no | 18; 24 |
| 23 | AI model | Usage rights | Multi-selection | One-time license; fee-based; research purposes only; non-commercial; restricted access; free of charge; creative commons; open source/permissive; copyleft/share alike; other (specify) (OECD[11]) | no | no | 18; 24 |
| 24 | AI model | Incident linked to interaction of multiple AI systems | Checkbox | If selected, please specify (short answer, limited characters) | no | no | 18; 24 |
| 25 | Task & output | Task(s) of AI system(s) | Multi-selection | Recognition/object detection; organisation/recommenders; event/anomaly detection; forecasting/prediction; interaction support/chatbots; goal-driven organisation; reasoning with knowledge structures/planning; content generation; other (specify) (OECD[4]) | no | no | 18; 24 |
| 26 | Task & output | Maximum autonomy level of AI system(s) | Single choice | No-action autonomy (human support); low-action autonomy (human-in-the-loop); medium-action autonomy (human-on-the-loop); high-action autonomy (human-out-of-the-loop); other (specify) (OECD[4]) | no | no | 18; 24 |
| 27 | Other | If applicable, action(s) taken | Open text, multi-selection | Prevention; mitigation; ceasing; remediation; other (specify for all) (OECD) | no | no | 18; 24 |
| 28 | Other | If applicable, steps to reproduce the incident | Open text | If selected, please specify (open text) | no | no | 18; 24 |
| 29 | Other | Additional information | Open text | N/A | no | no | 18; 24 |

## Citation markers used in the sub-criteria

From the paper's reference list (p. 26): OECD[1] is OECD (2023), "Stocktaking for the development of an AI incident definition", OECD Artificial Intelligence Papers No. 4, <https://doi.org/10.1787/c323ac71-en>. OECD[4] is OECD (2022), "OECD Framework for the Classification of AI systems", <https://doi.org/10.1787/cb6d9eca-en>. OECD[7] is the OECD Recommendation of the Council on Artificial Intelligence (2019), OECD-LEGAL-0449. OECD[11] is OECD (2021), "Tools for trustworthy AI", OECD Digital Economy Papers No. 312. ILOSTAT[8] is the ISIC classification; CISA[9] is the US National Critical Functions Set; EU[10] is Directive (EU) 2022/2557. The definitions behind the severity and harm-type values live in OECD[1], which has not been read for this transcription.

## Annex C: links between an AI system and an incident (p. 25)

Criterion 3 points to Table C.1, which defines six categories. The paper says they are not exhaustive and not mutually exclusive. Puente's `ai_involvement` field uses one code per category, plus `other`.

| Category | Type of involvement | Puente code |
|---|---|---|
| Direct cause | Direct | `direct_cause` |
| Contributing factor | Direct | `contributing_factor` |
| Failure to act | Direct | `failure_to_act` |
| Overreliance and intentional misuse | Indirect | `overreliance_or_intentional_misuse` |
| Human error | Indirect | `human_error` |
| Failure to comply with legal frameworks | Indirect | `failure_to_comply_with_legal_frameworks` |
