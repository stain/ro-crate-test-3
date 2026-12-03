---
name: add-property
description: Add a property to a kind of entity the RO-Crate profile already describes, or change whether a property is required, recommended or optional.
---

# Add or change a property

The user asks for a property on a kind of entity the profile already has a
page for in `docs/dev/entities/`, for example "a lab note should say which
instrument was used", or "make the licence optional". Read `AGENTS.md` and
the `profile-repository` skill (`.agents/skills/profile-repository/`)
first, and use the skills in
`.agents/skills/` (`ro-crate-spec`, `ro-crate-create`, `ro-crate-masp`).

Talk to the user in their terms: "property", "required" (MUST),
"recommended" (SHOULD), "optional" (MAY). Do not use "shape", "MASP" or
"SHACL" unless they do.

## Find out

From the task, or by asking in one short list of questions: which kind of
entity, which property, whether it is required, recommended or optional,
how many values it may have, and what a value is (text, a date, a link to
another kind of entity, an identifier, one of a fixed set).

## Choose the property

- Prefer an established property: RO-Crate's own, schema.org, then
  community vocabularies. Check that it exists and is meant for this kind of
  entity; do not invent one. A property outside schema.org goes into
  `docs/dev/entities/context.yaml` with its checked IRI.
- If the value is another kind of entity the profile does not describe yet,
  say so, and offer to add it (the *add-entity* agent's instructions).
- If no existing property fits, propose a term of the profile's own (in
  `docs/terms/`) and ask before adding it.

## Write

1. The row in the Properties table of the entity's page: Property, Level,
   Count, Value, Description. Explain anything a reader needs below the
   table.
2. The specification, `docs/dev/index.md`, if it describes this entity's
   properties in prose.
3. The example: if the property is required, every example must have it;
   otherwise add it to one example to show it. Examples must still pass.
4. If the property is required, a fixture in
   `tests/fixtures/<what-it-breaks>/` without it, which must fail.
5. Run `python scripts/profile_tool.py generate`, then `check`,
   `validate`, `npx --no-install markdownlint-cli2` and
   `mkdocs build --strict`. Never edit `docs/dev/profile/` or released
   versions (`docs/<version>/`) by hand.

## When you finish

In plain words: what changed for which kind of entity, the property you
chose and why, the validation results as they are, and any questions left
open. Making a property required that was not is a breaking change for
existing crates: say so.
