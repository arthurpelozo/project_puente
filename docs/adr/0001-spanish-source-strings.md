# ADR-0001: Spanish source strings for gettext

Status: accepted
Date: 2026-12-19

## Context

Every user-facing string goes through gettext. When a catalog has no translation for a string, gettext shows the message id itself. So the language of the message ids decides what a person sees whenever a catalog is incomplete, and catalogs will often be incomplete here: the intake wording is going to change many times during co-design with Kamanau and affected people (design section 13, Q1).

With English message ids, every gap in the `es_CL` catalog shows English to a Chilean reporter in the middle of describing what happened to them. That is the failure that matters most and also the easiest one to miss in review, because the developer reading the page probably reads English.

The wording is also designed in Spanish. The Spanish text is the original, and the other languages are translations of it.

## Decision

Message ids are written in Chilean Spanish, in the templates and in Python. The `es_CL` catalog exists with empty `msgstr` values, so gettext falls back to the source text. `en` and `pt_BR` translate from Spanish. Catalogs are compiled in memory from the `.po` files at startup, so there are no `.mo` files in the tree.

## Consequences

- An incomplete catalog shows Spanish, which is the right fallback for the people Puente serves.
- Contributors who do not read Spanish see Spanish in the templates. The English catalog (`PUENTE_DEFAULT_LOCALE=en`) and the comments in English help with that.
- Changing the Spanish wording changes the message id, so the English and Portuguese translations of that string drop out until someone updates them. Until then the page shows the new Spanish text.
- `tests/unit/test_i18n.py` checks that every catalog holds exactly the strings in the source, that the English catalog is complete and keeps its `%(name)s` placeholders, and that no template shows text outside gettext.

## Alternatives considered

**English message ids.** The common convention, and what most tools assume. Rejected because an incomplete Spanish catalog falls back to English, and because Spanish would become a translation of an English original.

**Symbolic keys** (`intake.step1.title`). Decouples wording from code, but templates become unreadable without the catalog open, every string needs an `es_CL` entry before it shows anything, and a missing key shows the key itself to the reporter.
