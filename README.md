<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/hero-dark.svg">
    <img alt="Puente: report harms from AI and neurotechnology, and turn them into evidence that holds up" src="docs/assets/hero-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/arthurpelozo/project_puente/actions/workflows/ci.yml"><img alt="CI" src="https://github.com/arthurpelozo/project_puente/actions/workflows/ci.yml/badge.svg"></a>
  <img alt="status: prototype, fictional data only" src="docs/assets/badges/status.svg">
  <a href="#eight-promises"><img alt="promises tested: 2 of 8" src="docs/assets/badges/promises.svg"></a>
  <a href="docs/standards/oecd-crf-criteria.md"><img alt="OECD criteria: 8 mapped, 6 partial, of 29" src="docs/assets/badges/oecd.svg"></a>
  <br>
  <a href="schema/README.md"><img alt="record format v0.1.0, JSON Schema 2020-12" src="docs/assets/badges/format.svg"></a>
  <a href="scripts/check_third_party.py"><img alt="third parties at runtime: none" src="docs/assets/badges/third-parties.svg"></a>
  <a href="#licence"><img alt="licence: MPL-2.0 and CC BY 4.0" src="docs/assets/badges/licence.svg"></a>
</p>

<p align="center">
  <a href="#why-puente">Why</a> ·
  <a href="#what-puente-does-differently">What is different</a> ·
  <a href="#how-a-report-travels">How it works</a> ·
  <a href="#eight-promises">Promises</a> ·
  <a href="#run-it">Run it</a> ·
  <a href="#plan">Plan</a> ·
  <a href="docs/design.md">Design</a> ·
  <a href="#en-español">Español</a>
</p>

> [!IMPORTANT]
> Puente is a working prototype. It does not accept real reports, and every case, person, product and company in this repository is fictional.

Puente (Spanish for *bridge*) is an open-source system for reporting harms caused by AI and neurotechnology in Latin America, and for turning those reports into evidence that a lawyer, a regulator or the OECD can work with. It answers the challenge that Fundación Kamanau set as host organization of the Mozilla Foundation 2027-2028 Fellowship, and it starts in Chile, where the Constitution has protected brain activity since 2021 and the Supreme Court has already ordered a company to delete a user's brain data.

## Why Puente

Most harm from neural and cognitive data is invisible to the person it happens to. A school platform watches a student's eyes through the webcam, turns what it sees into an "attention" score and sends the score to the teacher; the student sees, at most, what the teacher does next. Kamanau's own announcement warns that harms to children and adolescents may be underrepresented in incident records, and children are also the least likely to report anything themselves. A form that asks people which right was violated will miss exactly those cases.

Puente asks only for what a person could observe (what they used, what they were told, what changed afterwards), lets a parent, a teacher or a legal clinic report with them or for them, and rebuilds the chain from signal to inference to use, noting at every step whether the person was told.

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/chain-school-dark.svg">
  <img alt="One data flow from a fictional example record: a school platform used a student's eye movements to infer attention and sent a score to the school, and the student was told at none of the four steps." src="docs/assets/chain-school-light.svg" width="100%">
</picture>
</p>

<sub>Drawn by <code>scripts/readme_assets.py</code> from a fictional record in <code>schema/examples/</code>, which the test suite validates. A test fails if this figure, or any badge above, no longer matches the data it comes from.</sub>

<details>
<summary><b>A second example: a consumer EEG headband</b></summary>
<br>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/chain-headband-dark.svg">
  <img alt="A second fictional record: the person was told that the headband recorded their brain activity and reported attention and stress, it is not known whether they were told about the derived features, and they were not told the recordings were used to train models." src="docs/assets/chain-headband-light.svg" width="100%">
</picture>

Here the person knew that the headband read their brain activity and reported attention and stress, but nobody told them the recordings would train the vendor's models. The record keeps that difference layer by layer, which is what a lawyer needs in order to argue about consent.
</details>

## What Puente does differently

A reporting platform needs a form, a database and a dashboard. Whether people use it, and whether what it produces holds up, depends on six other decisions. Each one is already visible in this repository.

<table>
<tr>
<td width="33%" valign="top">
<img src="docs/assets/icons/eye.svg" width="48" height="48" alt=""><br>
<b>It starts from what a person can see.</b><br>
People describe what they used, were told and noticed. Reviewers do the classifying, and the <a href="schema/README.md#extension-x-puente-neuro">neural data extension</a> records each layer of the data flow with what the person knew about it.
</td>
<td width="33%" valign="top">
<img src="docs/assets/icons/key.svg" width="48" height="48" alt=""><br>
<b>The reporter stays in charge.</b><br>
No account. Contact details are optional and sealed in a vault the web server cannot open. A receipt code lets the person follow the case and withdraw consent, one purpose at a time.
</td>
<td width="33%" valign="top">
<img src="docs/assets/icons/scales.svg" width="48" height="48" alt=""><br>
<b>Its evidence holds up.</b><br>
<a href="docs/design.md#53-evidence-tiers">Tiers</a> from T0 (received) to T5 (resolved by an authority), each change justified and logged, a lawyer's approval for T3, and a right of reply before any company is named in public.
</td>
</tr>
<tr>
<td width="33%" valign="top">
<img src="docs/assets/icons/shield.svg" width="48" height="48" alt=""><br>
<b>Its promises are checked by tests.</b><br>
<a href="#eight-promises">Eight promises</a> to reporters, each enforced by tests as the code it constrains arrives (two today). Every test run prints which ones are covered, and CI fails when a promise that is due has none.
</td>
<td width="33%" valign="top">
<img src="docs/assets/icons/bridge.svg" width="48" height="48" alt=""><br>
<b>Its format travels.</b><br>
The <a href="schema/README.md">record format</a> is open (CC BY 4.0). Every field says whether it may ever be published, and each of the 29 <a href="mappings/oecd_crf.yaml">OECD reporting criteria</a> is mapped or listed as a gap with the reason.
</td>
<td width="33%" valign="top">
<img src="docs/assets/icons/people.svg" width="48" height="48" alt=""><br>
<b>It reaches people through those they trust.</b><br>
Parents, teachers, legal clinics and unions can report with or for someone. The harm and rights lists in <a href="taxonomy/">taxonomy/</a> stay drafts until Kamanau and a community panel settle them.
</td>
</tr>
</table>

There is also no central database of reporters. Each organization that runs Puente keeps its own reporters' data and its own vault key, and what moves between organizations, or to the OECD, is a de-identified record sent with the reporter's consent. Growing to Brazil or Mexico means adding a rights file and a translation with a local partner. The full argument, with sources, is in [section 2 of the design](docs/design.md#2-what-puente-does-differently).

## How a report travels

```mermaid
flowchart LR
  P(["Person or intermediary"]) -->|"what they saw, used, were told"| I["Intake<br/>no account, IP never kept"]
  I --> C[("cases<br/>report and review")]
  I -.->|"optional contact, sealed"| V[("vault<br/>the web server cannot read it")]
  C --> R{"Review<br/>tiers T0 to T5"}
  R -->|"T3 and right of reply"| K["Kamanau<br/>litigation and advocacy"]
  R -->|"consent: international export"| O["OECD AI Incidents Monitor"]
  R -->|"cells under 5 suppressed"| A["Aggregate report<br/>counts, never prevalence"]
  P -.->|"receipt code: status and consent"| C
```

> [!NOTE]
> Built so far: the web app and its privacy edge, the separate `cases` and `vault` database schemas, the record format with its neural extension, the code lists, the OECD mapping, and the CI that checks all of it. Review, vault encryption, the intake form and the exports are the next phases (see [Plan](#plan)).

## See it

<p align="center">
  <img alt="Three phone screens of the Spanish home page: the introduction, the four steps a technology can take without the person seeing them, and the list of promises with their state" src="docs/assets/home-es.png" width="92%">
</p>

<sub>The Spanish home page at 360 px wide, as served by <code>docker compose up</code>. Each promise says whether a test already enforces it, and <code>tests/unit/test_pages.py</code> fails if the page claims more than the test suite does.</sub>

## Eight promises

These are promises to the people who report. Tests carry `@pytest.mark.hard_rule("Hn")`, the ledger in [`tests/conftest.py`](tests/conftest.py) prints their state on every run, and CI fails if a promise due by the current phase has no passing test.

| | Promise | How it is enforced | State |
|---|---|---|---|
| H1 | Identity and contact data never share a table or database role with case content | Separate `vault` schema and role, sealed-box encryption; the record format has no field for contact data | schemas in place, tests due in phase 2 |
| H2 | Report content never reaches a third-party service | CSP `default-src 'self'`, no outbound HTTP client, a CI scan of shipped code for outside domains | **tested** ([tests](tests/security/test_h2_no_third_party.py)) |
| H3 | No IP address or user agent is logged on intake routes | Client data removed at the ASGI edge before any code runs ([ADR-0002](docs/adr/0002-intake-anonymity-at-the-asgi-edge.md)); checked against a real uvicorn server and the built image | **tested** ([tests](tests/security/test_h3_intake_anonymity.py)) |
| H4 | No product is publicly linked to a harm below tier T3 or without a right of reply | Exports read each field's `x-puente-visibility` annotation | due in phase 5 |
| H5 | Public outputs are aggregates, with cells below 5 suppressed | Suppression with property-based tests | due in phase 5 |
| H6 | Any use beyond review needs a purpose-specific consent the reporter can revoke | Consent ledger checked by every export | due in phase 2 |
| H7 | Uploads lose their metadata and are stored encrypted | Sanitizer tested on files carrying GPS data | due in phase 3 |
| H8 | Counts are never labelled as prevalence or incidence | Fixed methodology notice in every report | due in phase 5 |

## Run it

You need Docker with Compose, or Python 3.12 with [uv](https://docs.astral.sh/uv/) and PostgreSQL 16.

```bash
cd deploy
cp .env.example .env    # then set both passwords to the same new value
docker compose up --build
```

Open <http://localhost:8000>. Compose starts PostgreSQL, applies the migrations and then starts the app. To run the app outside Docker, from the repository root (it reads the same `deploy/.env`):

```bash
uv sync
docker compose -f deploy/compose.yml up -d db
uv run puente db upgrade
uv run puente keys generate
uv run uvicorn puente.web.app:create_app --factory --reload
```

`PUENTE_DEFAULT_LOCALE=en` serves the English catalog for reviewers who do not read Spanish.

<details>
<summary><b>Development commands</b></summary>

```bash
uv run pytest                                  # database tests need PUENTE_TEST_ADMIN_DATABASE_URL
uv run ruff check && uv run ruff format --check
uv run mypy                                    # strict on src, tests and scripts
uv run python scripts/check_third_party.py     # rule H2
uv run python scripts/i18n_update.py           # after changing a user-facing string
uv run python scripts/schema_tools.py validate record.json
uv run python scripts/generate_schema_docs.py  # after changing the schema or a code list
uv run python scripts/readme_assets.py         # after changing what a badge or figure shows
```

User-facing strings are written in Chilean Spanish and translated from there ([ADR-0001](docs/adr/0001-spanish-source-strings.md)). Each dependency has one line in [docs/adr/dependencies.md](docs/adr/dependencies.md) with the reason for it and the alternative that was turned down.
</details>

<details>
<summary><b>What is in the repository</b></summary>

```text
src/puente/
  web/         app factory, templates, CSP, the H3 scrub, translation catalogs
  intake/      /reportar, closed until phase 3
  status/      /estado, closed until phase 3
  crypto/      development keys now; sealed boxes and receipt codes in phases 2 and 3
  db/          Alembic migrations for the cases and vault schemas
  core/        pure domain logic, no I/O (a test enforces it)
  review/      staff workflow, phase 4
  exports/     record and OECD exports, phase 5
  analysis/    aggregate report with suppression, phase 5
schema/        Puente Incident Record v0.1, neural extension, valid and invalid examples
taxonomy/      draft code lists: technology, setting, harm, rights, groups, neural layers
mappings/      OECD common reporting framework mapping
scripts/       H2 scan, i18n, record validator, schema docs and README figures
deploy/        Dockerfile, Compose file and Caddy configuration
tests/         unit, security (one file per rule), integration against PostgreSQL
docs/          design, OECD transcription, decision records, README figures
```
</details>

To report a security problem, use GitHub's private vulnerability reporting on this repository (Security tab, "Report a vulnerability") and leave real personal data out of the report.

## Plan

The prototype covers the base and the record format. Everything else is planned for the fellowship year, and it is built against the reporting process, categories and consent rules that Kamanau and a community panel settle in the first quarter, so that nobody is asked to fill in a form designed without them.

```mermaid
gantt
  dateFormat YYYY-MM-DD
  axisFormat %b %Y
  todayMarker off
  section Prototype
    Base and record format (phases 0 and 1)               :done, p0, 2026-12-01, 2026-12-19
  section Fellowship
    Co-design with Kamanau, format v0.2, threat model     :q1, 2027-06-01, 2027-08-31
    Spanish reporting and review workflow, MozFest        :q2, 2027-09-01, 2027-11-30
    Pilot with Chilean partners, external security review :q3, 2027-12-01, 2028-02-29
    Stable format and platform, aggregate report          :q4, 2028-03-01, 2028-05-31
```

| Quarter | Work | Done when |
|---|---|---|
| Jun to Aug 2027 | Reporting process, user needs, consent rules and evidence categories, defined with Kamanau and a community panel; format v0.2; threat model | Kamanau and the panel approve the categories and the consent rules |
| Sep to Nov 2027 | The Spanish reporting interface and Kamanau's review workflow (phases 2 to 4), tested on historical and synthetic cases; MozFest | A synthetic report goes from a phone to tier T3 in Kamanau's review, with a right of reply on record |
| Dec 2027 to Feb 2028 | A pilot with two or three Chilean partner organizations, looking at usability, reporting barriers and the quality of what is collected; an external security review | Real reports pass through every tier, and the security findings are fixed |
| Mar to May 2028 | Format and platform v1.0, the aggregate report, a written verification process, and an assessment of which cases could go to international monitoring | An organization outside Kamanau can run Puente from the documentation |

After the fellowship, the next step is a youth-led inquiry. Arthur Pelozo, who builds Puente, is a member of UNICEF Generation Unlimited's Global Young People's Action Team for 2026-2028 and plans to take the questions behind Puente to young people in other countries: do they meet the same profiling, automated decisions and inferences from sensitive data, and the same lack of anywhere to report them? If they do, Puente can be adapted with youth organizations there, on the same open format.

Ten choices belong to Kamanau and the people Puente serves, among them who holds the vault key, whether minors can report directly, retention periods, the right-of-reply procedure and whether cases go to the OECD. The code implements each as a configurable default marked provisional, and the [design](docs/design.md#14-open-decisions) lists them all.

## Licence

Code is under the Mozilla Public License 2.0 ([LICENSE](LICENSE)). The record format (`schema/`) and the documentation (`docs/`) are under CC BY 4.0 ([schema/LICENSE.md](schema/LICENSE.md)), so other organizations can adopt them; everything else, the code lists included, is under MPL-2.0. Both choices are provisional until open decision D6 is settled. The vendored copy of htmx is 0BSD.

---

## En español

Puente es un sistema de código abierto para reportar daños causados por la inteligencia artificial y la neurotecnología en América Latina, y para convertir esos reportes en evidencia que sirva a una abogada, a un regulador o a la OCDE. Responde al desafío que Fundación Kamanau planteó como organización anfitriona del Fellowship 2027-2028 de la Fundación Mozilla, y parte en Chile, donde la Constitución protege la actividad cerebral desde 2021 y la Corte Suprema ya ordenó a una empresa borrar los datos cerebrales de un usuario.

> [!IMPORTANT]
> Puente es un prototipo y no recibe reportes reales. Todos los casos, personas, productos y empresas de este repositorio son ficticios.

**Por qué.** La mayor parte del daño con datos neuronales y cognitivos es invisible para quien lo sufre. Una plataforma escolar observa los ojos de una estudiante por la cámara, convierte eso en un puntaje de "atención" y se lo envía a su profesor; la estudiante ve, como mucho, lo que el profesor hace después. Fundación Kamanau advierte que los impactos sobre niños, niñas y adolescentes pueden quedar subrepresentados en los registros, y son también quienes menos reportan por su cuenta. Un formulario que pregunta qué derecho se vulneró deja fuera justamente esos casos. Por eso un padre, una madre, una profesora o una clínica jurídica pueden reportar junto a la persona afectada o en su nombre. Puente pregunta solo lo que la persona pudo observar (qué usó, qué le dijeron, qué cambió después) y el registro reconstruye la cadena desde la señal hasta la inferencia y el uso, anotando en cada paso si la persona fue informada.

**Qué lo hace distinto.** Quien reporta no crea cuenta, sus datos de contacto son opcionales y quedan sellados en una bóveda que el servidor web no puede abrir, y con un código puede seguir su caso y retirar su permiso para cada uso. Cada caso tiene un nivel de evidencia, de T0 (recibido) a T5 (resuelto por una autoridad), y ninguna empresa se nombra en público antes de T3 y de darle la oportunidad de responder. Cada una de las ocho promesas a quienes reportan se comprueba con pruebas automáticas a medida que llega el código que la afecta (hoy, dos), y la integración continua falla si a una promesa que ya corresponde le faltan pruebas. El formato del registro es abierto, cada campo dice si alguna vez puede publicarse, y los 29 criterios de la OCDE para reportar incidentes de IA están mapeados o marcados como brecha con su motivo. No hay una base central de personas que reportan: cada organización guarda sus propios datos y su propia llave. Las listas de daños y de derechos son borradores hasta que Kamanau y un panel de personas afectadas las definan.

**Cómo probarlo.**

```bash
cd deploy
cp .env.example .env    # y cambia las dos contraseñas por un mismo valor nuevo
docker compose up --build
```

Luego abre <http://localhost:8000>. El diseño completo, con fuentes, está en [docs/design.md](docs/design.md) (en inglés). La licencia del código es MPL-2.0 y la del formato y la documentación es CC BY 4.0; las dos son provisorias hasta que se resuelva la decisión D6.
