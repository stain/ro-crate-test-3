---
name: profile-repository
description: How this RO-Crate profile repository works, made from the RO-Crate MASP profile template. Use before changing anything in it - entity pages (docs/dev/entities/*.md), the profile's metadata, terms, examples, fixtures, the site menu or a release - and when running or reading scripts/profile_tool.py (generate, check, validate, release) or scripts/setup_profile.py.
---

# Working in an RO-Crate profile repository

This repository holds one RO-Crate profile: a specification for readers, and
machine-readable rules (a MASP Profile Crate, and SHACL generated from it) for
validators and editors. Both come from the same Markdown files, so they always
agree. The general RO-Crate and MASP skills (`ro-crate-spec`, `ro-crate-create`,
`ro-crate-masp`, `ro-crate-validator`) explain the formats; this skill explains
how this repository uses them. `AGENTS.md` has the ground rules and
`DEVELOPMENT.md` the full instructions for people.

## Sources and generated files

Edit only the sources; regenerate the rest with
`python scripts/profile_tool.py generate`.

| Source (edit) | Generated (never edit) |
|---|---|
| `docs/dev/index.md`: the specification; its front matter holds the profile's name, description, licence, authors and date | `docs/dev/profile/ro-crate-metadata.json`: the Profile Crate with the MASP rules |
| `docs/dev/entities/*.md`: one page per kind of entity | `docs/dev/profile/shacl/<token>/dev/`: SHACL for rocrate-validator |
| `docs/dev/entities/context.yaml`: IRIs of non-schema.org terms | `docs/terms/index.md`: the terms page |
| `docs/terms/ro-crate-metadata.json`: the profile's own terms | the site, rules pages and previews (built in CI) |
| `docs/dev/examples/<name>/`: valid example crates | |
| `tests/fixtures/<name>/`: invalid crates, each breaking one requirement | |

`mkdocs.yml` `extra.profile` holds the IRI `base` (ending in `/`) and the
`token`. The development version's IRI is `<base>dev`, a release's
`<base><version>`, a term's `<base>terms#<Name>`.

## Entity pages

Each kind of entity a crate has (the root dataset, a lab note, a person, a
sample) is one page, `docs/dev/entities/<Name>.md`:

```markdown
---
types: [File, NoteDigitalDocument]
---

# Lab note

A note taken while working in the lab.

Advice and examples for readers, as long as needed.

## Properties

| Property      | Level  | Count | Value                             | Description              |
|---------------|--------|-------|-----------------------------------|--------------------------|
| `name`        | MUST   | 1     | text                              | A title for the note.    |
| `dateCreated` | MUST   | 1     | date                              | When the note was taken. |
| `author`      | MUST   | 1..*  | [Person](Person.md)               | Who took the note.       |
| `about`       | SHOULD | 1..*  | [Biological sample](BioSample.md) | The samples it is about. |
```

Front matter:

- `types`: the `@type` values, as written in crates, an entity must **all**
  have to be this kind of entity. Prefer the most specific established
  types; a file in the crate is `File` plus its specific type.
- `root: true`: only on the page of the root dataset (the template's
  `Root.md`). It adds the rules that find the root through the metadata
  descriptor.
- `count` (optional): how many such entities a crate has, `1`, `0..1`,
  `1..*`, `0..*`.
- `class` (optional): the rule's name, if not the file name.

Readers see the entity pages inside the specification, as subsections of
its `## Requirements` section: `hooks/entities.py` inserts them, root first,
where `docs/dev/index.md` has the line `<!-- entities -->`, shifts their
headings two levels down, and turns links between entity pages into links
within the page. They are not published as pages of their own, so link to
them from `index.md` as `entities/<Name>.md` (the hook rewrites it).

Body: the `# heading` is the name; the **first paragraph** is the short
description copied into the rules (keep it one or two sentences); the rest is
for readers. The `## Properties` table needs exactly the columns Property,
Level, Count, Value, Description:

- **Property**: the JSON key in crates (`name`, `conformsTo`, `@id`).
- **Level**: `MUST`, `SHOULD` or `MAY`. Only MUST is enforced (a minimum
  count); SHOULD and MAY go into the description as recommendations. A MUST
  property needs a Count of at least 1.
- **Count**: values per entity; its upper bound becomes a maximum.
- **Value**, alternatives joined with `or`:
  - `text`, `date`, `datetime`, `number`, `integer`, `boolean`, `url`;
  - a Markdown link to another entity page, `[Person](Person.md)`: the value
    must be a reference to such an entity;
  - `this profile`: the profile's own IRI (for `conformsTo` on the root);
  - `any IRI`; an `<IRI>` (that exact reference); a `"literal"`; a
    `/regex/flags` pattern;
  - empty: any value (use it for references to entities the profile does not
    describe, such as a `license` URL).
- **Description**: what the property means for this kind of entity.

Terms: a type or property without a prefix is schema.org. Anything else,
under the name used in crates, goes into `docs/dev/entities/context.yaml`
with its IRI (`terms:`) and prefix (`prefixes:`). The template maps
`conformsTo` (Dublin Core) and `File` (schema.org `MediaObject`), as the
RO-Crate 1.3 context does. Check that every term exists; never invent one.

How a page becomes MASP (useful for reading validator output): the page is a
class rule `#class_<Name>` with `prov:specializationOf` the resolved types;
each row is a property rule `#prop_<property>_<Name>` with `domainIncludes`
the class rule, `rangeIncludes` the Value, `sh:minCount` for MUST and
`sh:maxCount` from Count; literal, IRI and pattern values become
`PropertyValue`s `#value_<property>_<Name>`.

## Doing common tasks

- **Add a kind of entity**: write its page; add the property that leads to
  it on the entity that refers to it (such as `hasPart` on `Root.md`); it
  appears in the specification by itself, so only mention it in the
  Overview if it helps; add it to an example; add a fixture that breaks
  one of its MUSTs. The *add-entity* agent describes this in full.
- **Add or change a property**: change the row; update examples (every
  example must still pass) and, for a MUST, add a fixture without it. Making a
  property required breaks existing crates: say so.
- **Change the profile's name, description, authors or licence**: the front
  matter of `docs/dev/index.md`.
- **A term of the profile's own** (when no existing term fits, after asking):
  a `DefinedTerm` in `docs/terms/ro-crate-metadata.json` with IRI
  `<base>terms#<Name>`; never remove or redefine a released term, deprecate it
  (`owl:deprecated`, `dct:isReplacedBy`, `skos:historyNote`). Map it in
  `context.yaml` to use it on entity pages.
- **The site menu** builds itself from `docs/.nav.yml` and
  `docs/dev/.nav.yml` (released versions appear by pattern), and shows the
  specification's outline, including each entity. Do not add pages to
  `mkdocs.yml`.
- **Release** only when the user asks: `python scripts/profile_tool.py
  release <version>` freezes `docs/dev/` as `docs/<version>/`; then commit,
  tag and push the tag. Never edit a released `docs/<version>/`.
- **A new copy of the template** (`template-dev/` exists): set it up with
  `python scripts/setup_profile.py --name ... --description ... --author
  "Name https://orcid.org/..."`, not by editing placeholders.

## Checking

Run after every change, and report the results as they are:

```sh
python scripts/profile_tool.py generate   # after editing sources
python scripts/profile_tool.py check      # generated files current, releases frozen, terms kept
python scripts/profile_tool.py validate   # examples pass, fixtures fail, both validators
npx --no-install markdownlint-cli2
mkdocs build --strict
```

The tools are installed by `npm ci` and `pip install -r requirements.txt`
(in Copilot's cloud agent, by `.github/workflows/copilot-setup-steps.yml`).

## When something fails

| Message | Meaning and fix |
|---|---|
| `unknown prefix in 'x:Y'` | add the prefix to `prefixes:` in `context.yaml` |
| `a MUST property needs a count of at least 1` | Count `0..1` or `0..*` with MUST: use SHOULD, or a Count from 1 |
| `links to X.md, which is not an entity page` | the Value links a page that does not exist in `entities/` |
| `the Properties table's columns must start Property \| Level \| Count \| Value` | fix the table header |
| `docs/dev/profile/ is out of date` | run `generate` and commit the result |
| `released docs/<version>/ changed since tag` | undo the change; fixes go into `docs/dev/` |
| `term ... was removed: deprecate it instead` | put the term back, marked deprecated |
| masp-validate: `Expected at least 1 instances of RO-Crate Metadata Descriptor` | an entity broke a property rule somewhere, so the chain from the root no longer counts; run `npx --no-install masp-validate --json` or rocrate-validator to see which property |
| validators fail on every crate, or masp-validate reports nonsense | the RO-Crate context at `w3id.org` could not be downloaded (offline or firewalled; Copilot needs `w3id.org` and `www.researchobject.org` on its allowlist); say so, do not report a pass |
| `awesome-nav: ... doesn't match any files` | a pattern in a `.nav.yml` without `ignore_no_matches: true` |
