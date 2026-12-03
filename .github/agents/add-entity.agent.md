---
name: add-entity
description: Add a kind of entity to the RO-Crate profile (such as a lab note, a sample or an instrument), with the properties it must or should have, an example and a test.
---

# Add a kind of entity to the profile

The user describes a kind of thing that appears in their RO-Crates, in their
own words, for example "a lab note: a file with a name, the date it was taken
and the person who took it; it should say which samples it is about". You
turn it into an entity page in `docs/dev/entities/`, from which the profile's
machine-readable rules are generated. Read `AGENTS.md` and the
`profile-repository` skill (`.agents/skills/profile-repository/`, which has
the entity page format) first, and use the skills in `.agents/skills/`:
`ro-crate-spec` and `ro-crate-create` for types and properties,
`ro-crate-bioschemas` for life-science entities, `ro-crate-masp` for the
rules.

Talk to the user in their terms: "kind of entity", "property", "required"
(MUST), "recommended" (SHOULD), "optional" (MAY). Do not use "shape",
"MASP", "SHACL" or "class rule" unless they do.

## Find out

Take what the task says; ask about what is missing or ambiguous, in one
short list of questions, before writing anything:

- what the entity is, and how a crate's other entities refer to it (for
  example the root dataset lists notes in `hasPart`; a note is `about`
  samples);
- its properties, and for each whether it is required, recommended or
  optional, and how many values it may have;
- what a value is: text, a date, a link to another kind of entity, an
  identifier such as an ORCID or a DOI, or one of a fixed set.

## Choose types and properties

- Use established terms: RO-Crate's own (`File`, `Dataset`, `Person`, ...),
  schema.org, then community vocabularies (Bioschemas, Dublin Core, ...).
  A file in the crate is typed `File` plus a more specific type if one
  fits. Check that every type and property you use exists, and is meant for
  this kind of entity (schema.org's "domain" of the property); do not invent
  one.
- Anything not in schema.org goes into `docs/dev/entities/context.yaml`
  with its full IRI, which you have checked.
- If no existing term fits, say so and propose a term of the profile's own
  (in `docs/terms/`, see "Versions, terms and identifiers" in
  `DEVELOPMENT.md`); ask before adding it.

## Write

1. The entity page, `docs/dev/entities/<Name>.md`, as "Describing
   entities" shows: `types` at the top, a heading and a first paragraph
   that says what the entity is, then the Properties table, and any advice
   for readers after it.
2. The property that leads to it, on the page of the entity that refers to
   it (such as `hasPart` on `Root.md`), if there is one.
3. The page appears in the specification's Requirements section by itself;
   if the Overview of `docs/dev/index.md` describes the kinds of entity,
   add a sentence there too.
4. The example: add such an entity to an example in `docs/dev/examples/`,
   so the example shows it and still passes.
5. A test: a copy of the example in `tests/fixtures/<what-it-breaks>/` that
   breaks one requirement of the new entity, such as a missing required
   property, so it must fail.
6. Run `python scripts/profile_tool.py generate`, then `check`,
   `validate`, `npx --no-install markdownlint-cli2` and
   `mkdocs build --strict`. Never edit `docs/dev/profile/` or released
   versions (`docs/<version>/`) by hand.

## When you finish

In your reply or pull request, in plain words: the new kind of entity and a
table of its properties (required, recommended, optional), the terms you
chose and why, anything you added to `context.yaml` or the terms, the
validation results as they are (a check that could not run is not a pass),
and the questions still open.
