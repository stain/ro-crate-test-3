# PLAN: a template repository for MASP-enabled RO-Crate profiles

Status: planning. The skeleton has the mkdocs setup (readthedocs theme,
Signposting override, markdownlint configuration) and the GitHub Actions
workflow copied from Five Safes, the rules page template in `masp/`, and the
two vendored scripts in `scripts/`. There is no profile yet.

This repository will become a template for writing an
[RO-Crate](https://www.researchobject.org/ro-crate/) profile as a human-readable
specification together with a machine-actionable
[Profile Crate](https://www.researchobject.org/ro-crate/specification/1.3/profiles.html#profile-crate)
whose [MASP](https://github.com/Language-Research-Technology/ro-crate-masp) rules
are the single source for validation: SHACL shapes for
[rocrate-validator](https://github.com/crs4/rocrate-validator), rules pages, a
spreadsheet copy and editor support. It generalises what was built by hand in
the [Five Safes RO-Crate](https://github.com/eScienceLab/Five-Safes-RO-Crate)
repository (branch `1.0`), first for the Five Safes core profile and its
Statistical Output Checking module, then for the EOSC AIssistant Agent
Resource Package (ARP) profile, which was drafted there and should later move
to a repository made from this template.

Work through the phases in order; each ends with something that builds and
validates. Record decisions in the [Decisions](#decisions) section as they are
made.

## Handover: start here

This repository was started on 2026-12-03 in a session working inside a
checkout of Five Safes RO-Crate, and then moved out. The next session does not
have that checkout or that conversation; everything needed is in this file and
on GitHub.

**Reference repository.** The work this template generalises is in
<https://github.com/stain/Five-Safes-RO-Crate>, branch `1.0` (the ARP work is
up to commit `995ff37`; the upstream `eScienceLab/Five-Safes-RO-Crate` does
not have it yet). Clone it into a scratch folder outside this repository to
read it, and do not commit it here. The paths in
[Where to copy from](#where-to-copy-from) are relative to that checkout.

**State.**

- Pushed to <https://github.com/stain/ro-crate-masp-profile-template>
  (`main`). GitHub Pages still has to be enabled with *Settings → Pages →
  Source: GitHub Actions*; see [DEVELOPMENT.md](../DEVELOPMENT.md), which also
  has the branch, build and release steps.
- Checked locally: markdownlint, `mkdocs build --strict`, and the workflow's
  rules page, example copy and preview steps (with the ARP Profile Crate as a
  stand-in). Until `docs/profile/ro-crate-metadata.json` exists, the rules
  step only warns.
- No profile, terms crate, examples or `scripts/check_crates.py` yet.

**Next steps, in order.**

1. Ask the user the [open questions](#open-questions) that phase 1 needs:
   whether to start from Eli's template, Markdown shapes or MASP as the source
   (see [Eli's template and a Markdown-first approach](#elis-template-and-a-markdown-first-approach)),
   repository name and home, copier or GitHub template, committing generated
   files, slash or hash term IRIs.
2. Ask whether `.github/workflows/pages.yml`, `overrides/main.html` and
   `mkdocs.yml`, which were copied from Five Safes (MIT there), stay CC0 here
   or are marked MIT like the stylesheet. The user has so far said only the
   scripts keep their licences and the stylesheet is MIT.
3. Finish phase 1: `package.json` with pinned npm tools, and the minimal
   example profile end to end (Profile Crate, one term, one example, one
   invalid fixture, SHACL, rules page, preview).
4. Continue with phases 2 to 7.

**Tool versions known to work** (December 2026):
`@crate-works/ro-crate-masp-tools@0.1.0` (`generate-masp-docs`),
`@crate-works/ro-crate-masp-validator@0.1.0` (`masp-validate`),
`ro-crate-html@0.1.6` (`rochtml`, needs the doctype prepended),
rocrate-validator 0.14.0 (PyPI `roc-validator`), `markdownlint-cli2@0.24.2`,
mkdocs 1.6 with `mkdocs-mermaid2-plugin`, Python 3.12, Node.js 22. Validate a
crate with a generated SHACL folder:
`rocrate-validator validate --extra-profiles-path <shacl-folder> -p <token>-<version> <crate>`
(add `-p ro-crate-1.3` for the base checks).

**Pending for the ARP profile** (phase 7), not decided yet:

- The ARP source documents are EOSC AIssistant's Google Docs (the ARP concept,
  the architecture briefing, the minimal requirements and an
  AIssistant-perspective minimal example). They are not public; ask the user
  for them if needed.
- A proposal to describe MCP servers better, awaiting the user's decision:
  each MCP server as a `SoftwareApplication` entity, the agent's
  `softwareRequirements` pointing to the servers it needs, and the server's
  tools listed with `featureList`.
- The ARP licence is MIT for now; EOSC AIssistant has not chosen one. The
  template suggests Apache-2.0.
- The w3id namespace `https://w3id.org/eosc-aissistant/` is not registered;
  the ARP's IRIs do not resolve yet.
- DPV AI 2.3's `ai:hasTrainingData`, `ai:hasValidationData` and
  `ai:hasTestingData` have shifted ranges, so the ARP uses FAIR4ML's
  `trainedOn`, `validatedOn` and `testedOn`. Not reported upstream yet.
- After the move, in Five Safes: link the AI Agent Execution module to the
  ARP's new location, and remove the ARP page from `mkdocs.yml`, its steps
  from `pages.yml` and its section from `README.md`.

## Contents

1. [Handover: start here](#handover-start-here)
2. [What the template provides](#what-the-template-provides)
3. [Licences](#licences)
4. [Proposed layout](#proposed-layout)
5. [Terms outside the versioned profiles](#terms-outside-the-versioned-profiles)
6. [External vocabularies and standards](#external-vocabularies-and-standards)
7. [Released profiles](#released-profiles)
8. [Modules](#modules)
9. [Build, checks and publishing](#build-checks-and-publishing)
10. [Lessons from the Five Safes and ARP work](#lessons-from-the-five-safes-and-arp-work)
11. [Eli's template and a Markdown-first approach](#elis-template-and-a-markdown-first-approach)
12. [Phases](#phases)
13. [Decisions](#decisions)
14. [First Copilot test (2026-12-03)](#first-copilot-test-2026-12-03)
15. [Second Copilot test (2026-12-03)](#second-copilot-test-2026-12-03)
16. [Known problems](#known-problems)
17. [Open questions](#open-questions)
18. [Where to copy from](#where-to-copy-from)

## What the template provides

For someone starting a new profile, the template should give, ready to edit:

- a specification page in Markdown, built with mkdocs and published on GitHub Pages;
- a Profile Crate (RO-Crate 1.3, `["Dataset", "Profile"]`) with MASP rules, its
  JSON-LD context, and an RO-Crate preview;
- a version-less term set, published apart from the versioned profile
  (see [Terms](#terms-outside-the-versioned-profiles));
- a register of the external vocabularies and standards the profile uses
  (see [External vocabularies](#external-vocabularies-and-standards));
- generated artefacts, never edited by hand: SHACL shapes, the rules page
  (`generate-masp-docs`), the spreadsheet copy, RO-Crate previews;
- example RO-Crates, valid and invalid fixtures, and CI that checks them with
  `masp-validate`, rocrate-validator (RO-Crate 1.3 and the profile's SHACL), and
  the repository's own consistency checks;
- FAIR Signposting `<link>`s in the specification page's `<head>`
  (`describedby` the Profile Crate, `cite-as` the permalink, `license`,
  `author`, `type`);
- a release process that freezes each released version at its own path, with
  w3id permalinks and a DOI;
- `AGENTS.md`, telling coding agents how to work in the repository and which
  skills to load.

## Licences

- The template itself, including the copied workflow and mkdocs
  configuration, is dedicated to the public domain with [CC0 1.0](../LICENSE).
  The exceptions keep their sources' licences, listed in `NOTICE` with the
  texts in `LICENSES/`: `scripts/masp_to_shacl.py` is Apache-2.0 (from
  ro-crate-skills), and `scripts/fix_xlsx_sync.py` and
  `docs/stylesheets/extra.css` are MIT (from Five Safes). A profile made from
  the template keeps those notices with those files.
- A profile made from the template chooses its own licence for its
  specification, Profile Crate, terms and examples. The template suggests the
  [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0), as the
  RO-Crate specification uses, and the template's setup (phase 6) should write
  it as the profile's `LICENSE`, the Profile Crate's `license`
  (`http://spdx.org/licenses/Apache-2.0`), the Signposting `license` link and
  `CITATION.cff`, unless the author chooses another.
- JSON-LD contexts and example crates could be CC0 even when the
  specification is Apache-2.0, as RO-Crate does; offer that as an option.

## Proposed layout

A first proposal, to be settled in phase 1. `<profile>` and `<version>` are
placeholders.

```text
AGENTS.md, CLAUDE.md          # agent card (CLAUDE.md imports AGENTS.md)
README.md, CITATION.cff, LICENSE   # the profile's licence, Apache-2.0 suggested
template-dev/                 # maintaining the template (PLAN.md); deleted in profiles made from it
mkdocs.yml                    # nav, exclude_docs for example payloads, extra.signposting
overrides/main.html           # Signposting <link>s from extra.signposting
requirements.txt              # mkdocs and plugins, pinned
package.json                  # pinned npm tools: masp tools, masp validator, ro-crate-html
.markdownlint-cli2.jsonc
.github/workflows/pages.yml   # build, check, deploy
.github/workflows/check.yml   # pull request checks, if kept separate
docs/
  index.md                    # the specification of the development version
  terms/
    index.md                  # one section per term, anchors = term names
    ro-crate-metadata.json    # the version-less term set, as its own crate
  profile/
    ro-crate-metadata.json    # the Profile Crate, MASP rules (source)
    context.jsonld            # prefixes and short terms the profile needs
  examples/<name>/            # example RO-Crates with payload files
  modules/<module>.md         # optional modules, each with its own Profile Crate
  modules/<module>/ro-crate-metadata.json
masp/
  profile-text.md             # template for the generated rules page
scripts/
  masp_to_shacl.py            # vendored from ro-crate-skills (Apache-2.0)
  fix_xlsx_sync.py            # keeps only real edits when syncing the spreadsheet back (MIT)
  check_crates.py             # repository checks (see below)
tests/fixtures/<name>/        # invalid crates, each breaking one requirement (valid ones are the examples)
generated (not committed, built in CI): shacl/, rules/, ro-crate-preview.html files, *.xlsx
```

Whether the SHACL folder and the spreadsheet are committed or only built is a
decision for phase 1: Five Safes commits both; committing makes them reviewable
in pull requests, building avoids stale copies. A middle way is to commit them
and have CI fail when regenerating them changes anything.

## Terms outside the versioned profiles

Problem seen in Five Safes (its `TODO.md`): terms were minted under the
versioned profile IRI, such as `https://w3id.org/5s-crate/1.0-DRAFT#EgressSnapshot`,
so every new version, and even leaving `-DRAFT`, changes every term's IRI and
breaks crates written against the earlier one. The ARP draft avoided this with
a version-less `DefinedTermSet`, `https://w3id.org/eosc-aissistant/arp-profile/terms/`.

Plan:

- **One version-less namespace per profile family**, such as
  `https://w3id.org/<profile>/terms/`, with slash IRIs
  (`.../terms/AgentCard`). The w3id rules redirect `terms/<Name>` to the term's
  anchor on the terms page, `terms/#<Name>`, and serve JSON-LD or Turtle by
  content negotiation. Decide slash or hash in phase 1; slash IRIs keep a
  separate document per term possible later.
- **A terms crate**, `docs/terms/ro-crate-metadata.json`: an RO-Crate whose root is
  the `DefinedTermSet` (or describes it), with one `DefinedTerm` per term
  (`name`, `description`, `termCode`, `inDefinedTermSet`), properties as
  `["DefinedTerm", "rdf:Property"]`, and SKOS mappings to other vocabularies
  (`skos:broadMatch`, `skos:closeMatch`, `skos:relatedMatch`). Consider making it a
  MASP schema crate, so editors can offer the terms.
- **The terms page**, `docs/terms/index.md`, generated from the terms crate or
  checked against it in CI, one heading per term.
- **Versioned profiles reference the term set**, with a `ResourceDescriptor` of
  role `vocabulary`, and list the terms they use. A profile version records which
  terms it introduced.
- **Term lifecycle**: a term's meaning never changes and a term is never
  removed. A replaced term stays, marked deprecated (`owl:deprecated true`, or
  `creativeWorkStatus` "Deprecated") with `schema:supersededBy` or
  `dct:isReplacedBy` its successor, and `skos:historyNote` saying since which
  profile version. Pick one convention in phase 2.
- **Value sets** (such as ARP's agent types `arp:A2A`, `arp:LangGraph`, ...) are
  terms in the same set, grouped by `DefinedTermSet`s of their own if they need a
  closed list for an `ItemList` constraint.
- **Examples need not describe the terms they use.** The Profile Crate (and the
  terms crate) describe them; MASP rules accept term values referenced only by
  IRI through a regex `PropertyValue` (`/^https?:\/\//`), as the ARP rules do. An
  example MAY describe them to make its own preview readable.

## External vocabularies and standards

Two kinds of external reference need different handling.

**Vocabularies whose terms a crate uses** (DPV and its extensions, FAIR4ML,
Workflow Run Crate terms, Dublin Core):

- Bind each prefix in the profile's `context.jsonld`, and repeat the warning
  that an unbound prefix silently turns `dpv:hasRisk` into an IRI with scheme
  `dpv`. Values in `@id` need full IRIs.
- List each vocabulary in the Profile Crate as a `DefinedTermSet` with
  `version` and `url`, linked by a `ResourceDescriptor` of role `vocabulary`, and
  each term the profile uses as a `DefinedTerm` with `termCode` and the
  vocabulary's own definition.
- **Verify every external term exists** before using it: a script downloads the
  vocabulary (for DPV: `curl -H 'Accept: text/turtle' https://w3id.org/dpv/ai`) and
  checks the IRIs the Profile Crate and examples use. The ARP work found that
  DPV AI 2.3's `ai:hasTrainingData`, `ai:hasTestingData` and
  `ai:hasValidationData` have shifted ranges; such findings go in the profile's
  notes and, upstream, as issues.
- Some contexts are needed in addition to the RO-Crate one, such as
  `https://w3id.org/ro/terms/workflow-run/context` for `ContainerImage`: list them
  in the specification and the examples.

**Standards that files conform to** (Agent Spec, A2A, MCP schemas, OpenAPI,
JSON Schema, Croissant, Bioschemas profiles, ...), following RO-Crate 1.3 and the
ARP draft:

- `conformsTo` names the **exact version**: a JSON Schema `$id`, a versioned
  specification URL, or a DOI. Never a "latest" URL.
- The exact version is typed `["CreativeWork", "Profile"]` (RO-Crate 1.3 types
  `conformsTo` targets as `Profile`; `Standard` is for `encodingFormat` targets)
  and identifies the standard as a whole with `dct:isVersionOf`, a version-less
  entity typed `["CreativeWork", "Standard"]`. A standard without versions is
  itself the `Profile`. Selecting "any version of A2A" is then the SPARQL path
  `dct:conformsTo/dct:isVersionOf`.
- The Profile Crate keeps a **register of recognised standards**: an `ItemList`
  of the version-less entities, each with `dct:hasVersion` the versions the
  profile recommends. Examples reference them by IRI and need not describe them.
- CI checks that every IRI an example references is described in the example or
  in the Profile Crate (the ARP check found an undescribed licence this way).

## Released profiles

Requirements:

- Each released version is served at its own path, such as
  `https://w3id.org/<profile>/<version>`, and never changes after release.
  `https://w3id.org/<profile>` (version-less) points to the latest release, and
  `https://w3id.org/<profile>/dev` or similar to the development version.
- The version-less profile entity, typed `["CreativeWork", "Standard"]` or
  `Profile`, lists released versions with `dct:hasVersion`; each version has
  `dct:isVersionOf` it, and `pav:previousVersion` the release before.
- Draft markers stay out of identifiers that outlive the draft: no `-DRAFT` in
  term IRIs (terms are version-less anyway), and a release candidate is a
  pre-release version with its own path, not a renamed draft.
- rocrate-validator requires the SHACL folder's version to match a version in
  the profile IRI ("Inconsistent versions found"): generate `shacl/<token>/<version>/`
  per release.
- Each release gets a DOI (GitHub release with Zenodo integration, or a
  deposit of the Profile Crate itself as an RO-Crate with `rocrate-zenodo`),
  `CITATION.cff`, a changelog entry, and `datePublished` and
  `creativeWorkStatus` set in the Profile Crate.

Options for building the versions, to decide in phase 4:

1. **Build from git tags**: CI checks out each release tag and builds it into
   `site/<version>/`, and the default branch into `site/dev/`. Releases stay
   immutable because tags are. Needs a CI matrix and a merge step.
2. **mike** (versioned mkdocs): deploys each version to the `gh-pages` branch
   under its own folder. Its version selector comes with the Material theme;
   the template keeps readthedocs (see [Decisions](#decisions)), so a selector
   would have to be added to `overrides/main.html`. mike also deploys from a
   `gh-pages` branch, while the copied workflow deploys with GitHub Actions.
3. **Frozen folders**: copy a release into `docs/<version>/` and never edit it.
   Simple, but duplicates everything in the main branch.

Option 1 is the likely choice; prototype it in phase 4.

The copied `.github/workflows/pages.yml` builds only the default branch into
the site root. Reshaping it for releases means: a job (or matrix) that builds
each release tag into `site/<version>/` and the default branch into
`site/dev/`; a version-less landing page or redirect to the latest release;
rules pages, SHACL and previews generated per version; a link from each page
to the other versions (in `overrides/main.html`); and a release workflow, run
on a tag, that checks the version in the Profile Crate, the SHACL folder,
`CITATION.cff` and the specification page agree.

w3id: one pull request to [perma-id/w3id.org](https://github.com/perma-id/w3id.org)
per profile family, with an `.htaccess` that redirects versions, `terms/<Name>`,
`context` and content negotiation (HTML page, `ro-crate-metadata.json`,
Turtle of the terms). Draft it in phase 4, submit when the first version is
released.

## Modules

A profile may have modules, as Five Safes does: each module is a profile of its
own (`isProfileOf` the core), with its own page, Profile Crate, MASP rules,
SHACL folder and examples, declared alongside the core in a crate's
`conformsTo`. The template should support zero or more modules with the same
layout and CI steps, generated per module from one list in a config file, so
adding a module does not mean editing the workflow by hand.

## Build, checks and publishing

CI steps, generalised from the Five Safes `pages.yml`:

1. markdownlint (`markdownlint-cli2`, with the Five Safes configuration, which
   checks link fragments).
2. `mkdocs build`. Example payload Markdown files are listed in `exclude_docs`
   and copied into the site as they are, because mkdocs would otherwise render
   them as pages.
3. For each Profile Crate: `generate-masp-docs` into `rules/` (fixing the
   `describedby` link one level up), and `masp_to_shacl.py` into `shacl/`
   (checked for changes if committed).
4. For each Profile Crate and example: `rochtml` (ro-crate-html 0.1.6), then
   prepend `<!DOCTYPE html>`, which it omits and RO-Crate 1.3 requires.
5. Validation, failing the build on errors:
   - each Profile Crate against the MASP profile;
   - each example and valid fixture: `masp-validate` exits 0, rocrate-validator
     passes `ro-crate-1.3` and the profile's SHACL;
   - each invalid fixture fails with `masp-validate` or SHACL (note the cases
     where only one of them can detect the problem);
   - `check_crates.py`: no duplicate `@id` (wpsld warns about them; a generator
     bug produced some in the ARP Profile Crate), every referenced IRI described
     in the crate or the Profile Crate, every file in an example folder described,
     every external term found in its vocabulary.
6. Deploy to GitHub Pages from the default branch; upload the site as an
   artifact for pull requests.

Local use: a `Makefile` or `scripts/build.sh` that runs the same steps, so
authors and agents run exactly what CI runs.

## Lessons from the Five Safes and ARP work

Carry these into the template's documentation and checks:

- MASP selects class rules by type only. A requirement on an entity marked by
  `additionalType` (a state schema, a check carrying a module term) cannot be a
  count; state it in the specification, or choose types that make it selectable
  (for example `File` + `SoftwareSourceCode` + `ComputationalWorkflow` for an
  agent definition).
- `masp-validate` only reports class counts; an entity failing a property rule
  just does not count. SHACL from `masp_to_shacl.py` checks every entity of a
  class. Say in the profile which reading is meant.
- A MASP range of `URL` rejects references to entities not described in the
  crate. Use a regex `PropertyValue` for "any IRI".
- RO-Crate 1.3 rules that tripped examples: a `ComputationalWorkflow` must be a
  `File`; every data entity, including an external `Dataset` referenced by DOI,
  must be reachable through `hasPart`; a `SoftwareApplication` needs `url` and
  `version`; the metadata descriptor's `conformsTo` should have a single value.
- Links from the specification to files generated after mkdocs (previews, rules
  pages) must be raw `<a href>`s: mkdocs does not rewrite links to files that do
  not exist when it builds.
- Signposting: GitHub Pages cannot send `Link` headers, so the links go in the
  HTML `<head>` via `overrides/main.html` and `extra.signposting` in `mkdocs.yml`.
- `generate-masp-docs -x` rewrites the whole JSON when syncing a spreadsheet back
  (RO-Crate 1.2, string counts, reordered lists); `fix_xlsx_sync.py` keeps only
  the edits.
- Check external facts before writing them: DOIs, versions, licences, schema
  `$id`s. The ARP work verified each with `curl` or the publisher's API.

## Eli's template and a Markdown-first approach

Proposed on 2026-12-03; the shapes part is now built (see
[Decisions](#decisions)), with a simpler table than the DCTAP columns below.

### Eli Chadwick's template

[eScienceLab/ro-crate-profile-template](https://github.com/eScienceLab/ro-crate-profile-template)
is a working template, where this repository is so far a plan:

- `0.1/profile.md`: a specification skeleton with guidance for authors
  (overview, inheritance, diagram, example, full specification, and a
  requirements table per class with MUST/SHOULD per property), published with
  Jekyll on GitHub Pages.
- `scripts/make_profile_crate.py`: builds the Profile Crate with
  [rocratepcc](https://pypi.org/project/rocratepcc/) 0.3.1 from metadata set
  as Python variables; `make_example.py` builds an example crate with
  ro-crate-py. Both run rocrate-validator (REQUIRED level) and `rochtml`.
- `0.1/context.json`: the profile's terms; each becomes a `DefinedTerm` in the
  Profile Crate.
- Versions as frozen folders (`0.1/`, copied for the next version).
- Apache-2.0, with Profile Crates and examples CC0. Its text cannot be copied
  into this CC0 template without the authors' agreement.

What it lacks compared with this plan: machine-checkable rules (the
requirements table is prose), CI validation, invalid fixtures, version-less
terms (its `context.json` sits in the version folder, the Five Safes
`1.0-DRAFT#Term` problem), external vocabularies, Signposting, modules,
releases with w3id and DOI.

Problems seen in its current state (read, not run):

- Three different profile IRIs: the Profile Crate's root is
  `https://example.org/my-profile/0.1`, the example's `conformsTo` is
  `https://esciencelab.org.uk/ro-crate-profile-template/0.1/profile`, and
  `profile.md` gives the permalink `.../0.1/profile.html`.
- The Markdown specification is referenced with a GitHub `tree/` URL; a file
  needs `blob/`.
- rocratepcc puts the `DefinedTerm`s of used types in the root's `hasPart`.
- The script rewrites the 1.2 context to 1.3 to work around rocratepcc
  ([issue #4](https://github.com/nfdi4plants/ROCratePCC/issues/4)).
- Validation is not in CI, and placeholder funders are in the published crate.

**rocratepcc** builds only the Profile Crate's packaging: root
`["Dataset", "Profile"]`, authors, licence, keywords, `ResourceDescriptor`s
(specification, example, guidance, constraint, `isProfileOf`) and `UsedType`s
(`DefinedTerm` with IRI, name, `termCode`). It has no class or property rules,
cardinalities or value lists, does not read Markdown, and makes no SHACL. It
can keep doing the packaging; the rules have to come from elsewhere.

### Shapes as Markdown files

Instead of editing MASP JSON-LD, authors write one Markdown file per shape,
`shapes/<Name>.md`, which is both the page readers see and the source the
rules are generated from:

- **YAML front matter**: `shape` (the shape IRI), `class` (the term),
  `specializes`, `types` (the `@type` values an entity carries), `label`,
  `crate.min`/`crate.max` (instances in the crate), `since`, and `prefixes`
  only this shape needs.
- **The first paragraph** after the `# <Name>` heading is the class
  description; further prose is guidance for the page only.
- **A `## Properties` table**, one row per property, with columns close to
  [DCTAP](https://github.com/dcmi/dctap): Property, Level (MUST, SHOULD, MAY),
  Repeatable, Node, Datatype, Shape (a link to another shape file),
  Constraint (a value, a `/regex/`, or a link to a value list), Note (a short
  description).
- **`### <property>` sections** for longer guidance on one property, page only.
- **`## Example`** JSON code blocks.

The two lengths of text work like docstrings: the first paragraph and the Note
cells are short and go into MASP (and so into editor forms, rules pages and
SHACL); everything else stays on the page.

A parser (`scripts/md_to_masp.py`) reads `shapes/*.md` and generates:

| Generated | From |
|---|---|
| DCTAP CSV, published in the Profile Crate (PROF role `constraints`) | the tables and front matter |
| MASP class rules: `name`, `description`, `prov:specializationOf`, `sh:minCount`/`sh:maxCount`, `skos:example` | front matter, first paragraph, examples |
| MASP property rules: `domainIncludes`, `rangeIncludes`, `sh:minCount`/`sh:maxCount`, regex `PropertyValue`, `ItemList`, `description` (prefixed with the Level when it is SHOULD or MAY) | table rows |
| SHACL | the generated MASP, with `masp_to_shacl.py` |
| `context.json` and the terms crate | term IRIs and the terms sections |

MASP then stays the machine-actionable form for `masp-validate`, SHACL and
editors, but is no longer edited by hand. rocratepcc, or a script of ours,
writes the packaging; the parser adds the rules.

What `generate-masp-docs` (masp-tools 0.1.0) renders for a class: heading,
`description`, `skos:example` list, a sentence and table from the class's
`sh:minCount`/`sh:maxCount`, and a table Property, Required (Yes/No),
Description, Range, Value, with `@type` as a row for the specialisation. It
does not show SHOULD versus MAY, property maximum counts or per-property
guidance, so the shape pages show more than the generated rules pages. The
generated pages remain useful for the "All properties" index and the value
lists.

Conventions the parser has to supply, because DCTAP has no field for them:

- the subclass relation (`specializes`, from the front matter; DCTAP can only
  require an `rdf:type`);
- which entities a shape applies to: those typed with its `class`, as MASP
  selects class rules by type only;
- SHOULD versus MAY (DCTAP's `mandatory` is true or false), kept in the Level
  column;
- shape IRIs (`ex:ResearcherShape`), which `dctap` wants and which never
  appear in crates.

Further points:

- **Prefixes**: shared ones (`schema`, `rdf`, `xsd`, the profile's own) in one
  place, `shapes/prefixes.yaml` or the profile's `context.jsonld`; front
  matter only adds a shape's own, and the parser fails on a conflicting
  redefinition.
- **Strict parsing**: an unknown Level, Repeatable value, prefix or shape link
  fails the build. Links between shapes are ordinary Markdown links, which
  markdownlint (MD051) and `mkdocs build --strict` check.
- **Requirements in prose only** (conditional ones, file layout) stay in the
  specification text with no count, as in MASP.
- **Padded tables** read well but re-pad a whole table when a column grows:
  ship a formatter (Prettier or mdformat with GFM tables) and check it in CI.
- **Spreadsheet round trips** (`generate-masp-docs -x`) would no longer feed
  back into the source.
- **Site generator**: mkdocs passes front matter to templates as `page.meta`
  (for the page header and Signposting); Jekyll does too. Includes differ
  (Jekyll `{% include %}` from `_includes/`, mkdocs `pymdownx.snippets`); pick
  one and have the parser resolve it the same way.

Prototype (scratch, not committed): a DCTAP CSV for a `Researcher` shape
(specialising `schema:Person`, requiring an `affiliation` to an
`Organization`) read by `dctap` 0.4.5 without warnings, and a Markdown version
whose tables a 40-line parser turns into the same TAP.

### Mappings with SSSOM

Mappings from the profile's terms to other vocabularies go in an
[SSSOM](https://w3id.org/sssom/) file, `mappings/<profile>.sssom.tsv`, instead
of SKOS triples written by hand. SSSOM records the predicate
(`skos:exactMatch`, `skos:closeMatch`, `skos:broadMatch`, ...) and also the
justification (`semapv:ManualMappingCuration`, ...), author, date and
confidence. Required per mapping: `subject_id`, `predicate_id`, `object_id`,
`mapping_justification`; per set: `mapping_set_id`. SSSOM only does mappings:
it cannot carry cardinalities, ranges or value lists, so it does not replace
the shapes.

- Generated from it: `skos:*Match` on each `DefinedTerm` in the terms crate,
  and a mappings table per term on the terms page.
- In the Profile Crate: the TSV as a `File` (`text/tab-separated-values`,
  `conformsTo` the pinned SSSOM version) in a `ResourceDescriptor` with role
  `http://www.w3.org/ns/dx/prof/role/mapping`.
- Checks: `sssom validate` (PyPI `sssom`, 0.4.23); every `subject_id` is a term
  of the profile; every `object_id` exists in its vocabulary; `predicate_id`
  is a SKOS mapping predicate (or `owl:equivalentClass`/`equivalentProperty`).
- The SSSOM schema's latest GitHub release is v1.0.0 (August 2024), but its
  site also has 1.1 and 1.2 documentation: check which is current before
  pinning.
- First content: the ARP profile's existing SKOS mappings, converted, with a
  check that the generated triples equal the current ones.

### Considered and not chosen

- **LinkML**: one YAML schema for classes, slots, cardinalities, enums and
  mappings, with SSSOM support and generators for SHACL, JSON Schema and docs
  (`linkml` 1.12.1). It would replace Markdown as the source and sit beside
  MASP rather than feed it.
- **DCTAP CSV as the source**: one row per statement with the shape ID
  repeated on every row; poor diffs and not readable as documentation. Kept as
  a generated, published form.
- **Extending rocratepcc**: it has no model for rules.

## Phases

1. **Skeleton** (in this repository)
   - [ ] Decide the open questions below, the layout, and template mechanics.
   - [x] Copy mkdocs (readthedocs theme), the Signposting override, the
     markdownlint configuration and the Pages workflow from Five Safes, with
     the workflow's rules pages driven by a `PROFILE_CRATES` list
     (2026-12-03). Not yet run on GitHub.
   - [x] Pin the npm tools in `package.json` and `package-lock.json`, and
     rocrate-validator in `requirements.txt`; install them for Copilot's
     cloud agent in `copilot-setup-steps.yml` (2026-12-03).
   - [ ] A minimal example profile ("example-profile") with one class rule, one
     term, one example crate and one invalid fixture, end to end.
2. **Terms**
   - [x] Terms crate (`docs/terms/ro-crate-metadata.json`) and generated terms
     page, hash IRIs `<base>terms#Name`, deprecation with `owl:deprecated`,
     `dct:isReplacedBy` and `skos:historyNote`, and a check that released
     terms are never removed (2026-12-03).
   - [ ] Rules accepting term values by IRI; check that every term used is defined.
3. **Checks and CI**
   - [ ] `check_crates.py` and the validation steps; build script shared by CI and
     local use.
   - [ ] Pull request builds with an uploaded preview.
4. **Releases**
   - [x] Versions as frozen folders (`docs/<version>/`, copied from
     `docs/dev/` by `scripts/profile_tool.py release`), a landing page listing
     them, and checks that released folders match their tags (2026-12-03).
   - [x] Draft the w3id `.htaccess` (tested on Apache 2.4) and README, with
     instructions in DEVELOPMENT.md (2026-12-03).
   - [ ] DOI on release; `CITATION.cff`; links between versions
     (`pav:previousVersion`, `dct:isVersionOf`) in the Profile Crates.
5. **Modules**
   - [ ] Optional modules driven by a config list.
6. **Template mechanics**
   - [ ] Parametrise names, IRIs, token, licence and authors (copier or GitHub
     template plus a setup script), and document "starting a new profile".
   - [x] `scripts/setup_profile.py` and the *Set up profile* workflow (a form
     in the Actions tab) fill in the placeholders from the profile's name,
     description, authors, licence, base and token in seconds, instead of
     the agent's six minutes in the second Copilot test (2026-12-03).
   - [x] A Copilot custom agent, `.github/agents/setup-profile.agent.md`, that
     sets up a new copy with a minimal hello world draft (2026-12-03). Not yet
     tried on GitHub.
   - [x] Custom agents *add-entity* and *add-property*, which turn a plain
     description into an entity page, example and fixture (2026-12-03).
   - [ ] More custom agents: add terms (with SSSOM mappings), check
     consistency (specification, entity pages, examples and terms agree),
     prepare a release.
7. **First users**
   - [ ] Move the ARP profile from Five Safes into a repository made from the
     template (see below).
   - [ ] Consider moving Five Safes onto the template's build.

### Moving the ARP profile out

From Five Safes `docs/modules/agent-resource-package*` and
`masp/agent-resource-package-text.md`: the specification page, the Profile
Crate, `context.jsonld`, SHACL, and both examples. Its terms already use the
version-less `https://w3id.org/eosc-aissistant/arp-profile/terms/`, so they
become the terms crate as they are. Afterwards, the Five Safes AI Agent
Execution module links to the ARP's new location.

## Decisions

Record each decision here with its date and reason.

- 2026-12-03: The template's MASP rules are the single source; SHACL, rules
  pages and spreadsheets are generated from them.
- 2026-12-03: Terms live in a version-less namespace outside the versioned
  profiles.
- 2026-12-03: The template is CC0 1.0, except files copied from elsewhere,
  which keep their licences (see `NOTICE`); profiles made from it are suggested to use Apache-2.0 (see [Licences](#licences)).
- 2026-12-03: Keep the Five Safes setup: mkdocs with the readthedocs theme,
  `overrides/main.html` for Signposting, the same GitHub Actions workflow
  (reshaped for releases in phase 4).
- 2026-12-03: Vendor `masp_to_shacl.py` (from ro-crate-skills, commit 6f90742,
  since updated to release v0.3.2)
  and `fix_xlsx_sync.py` (from Five Safes) in `scripts/`, keeping their
  licences (Apache-2.0 and MIT). The stylesheet from Five Safes is MIT.
- 2026-12-03: Keep what is only for maintaining the template (this plan) in
  `template-dev/`, which a profile made from the template deletes. The root
  `AGENTS.md` is written for working on a profile, with a short section for
  maintaining the template, so an agent in a new copy writes the profile
  instead of continuing this plan.
- 2026-12-03: Commit the agent skills of ro-crate-skills in `.agents/skills/`,
  pinned to a release (v0.3.2) with `gh skill install`, so GitHub Copilot's
  cloud agent and other agents have them without installing anything.

- 2026-12-03: Layout, as the first Copilot test chose it: SHACL committed in
  `docs/profile/shacl/<token>/<version>/`; valid examples in
  `docs/examples/<name>/`; invalid fixtures in `tests/fixtures/<name>/`, not
  published. Settles "commit generated SHACL" for SHACL (spreadsheets still
  open); CI should check that regenerating it gives no diff (phase 3).
- 2026-12-03: Prepare Copilot's cloud agent: pinned tools installed in
  `copilot-setup-steps.yml` (it runs before the agent's firewall), and each
  profile adds `w3id.org`, `www.researchobject.org` and `unpkg.com` to its
  Copilot firewall allowlist, which a template cannot ship.

- 2026-12-03: Released versions are frozen folders, `docs/<version>/`,
  copied from the development version `docs/dev/` (IRI `<base>dev`), so every
  version stays browseable and its IRIs resolve on GitHub Pages; CI fails if a
  released folder differs from its tag. Chosen over building from tags or
  keeping built sites as release assets. rocrate-validator accepts the
  development version as profile `<token>` (no version), released ones as
  `<token>-<version>`.
- 2026-12-03: Term IRIs are hash IRIs, `<base>terms#Name`: they resolve on
  GitHub Pages and through one w3id rule. The terms crate is the source; the
  terms page is generated from it and committed.
- 2026-12-03: Page metadata (version, status, permalink, Signposting) moves to
  each page's front matter, read by `overrides/main.html`, so it travels with
  a frozen copy.

- 2026-12-03: Shapes as Markdown, one page per class in
  `docs/<version>/shapes/` with a Property | Level | Count | Value |
  Description table, are the source of the MASP rules; the profile's
  metadata is in the specification's front matter; `profile_tool.py
  generate` writes the whole Profile Crate and the SHACL, and `check` fails
  if they are out of date. This replaces "the MASP rules are the source"
  above (the MASP rules are still what the validators read). Tested by
  rewriting the first Copilot test's profile as four shapes: its example
  passes and its fixture fails both validators. Not done yet: terms and value
  lists (`ItemList`) in Markdown, SSSOM mappings, a JSON-LD context for crates
  generated from `shapes/context.yaml`.

- 2026-12-03: "Shapes" are called *entity pages* (`docs/<version>/entities/`):
  profile authors think of the kinds of entity in their crates, not of SHACL
  shapes. The documentation and agents speak of entities, properties, and
  required, recommended or optional; "shape", "MASP" and "SHACL" only where
  they mean those formats.

- 2026-12-03: The site's menu is built by the `mkdocs-awesome-nav` plugin
  (MIT, pinned) from `.nav.yml` files with patterns, so new entity pages and
  released versions appear without editing `mkdocs.yml` (found when the
  second test's entity page was missing from the menu).

- 2026-12-03: A skill of the template's own, `.agents/skills/profile-repository/`,
  explains the repository's way of working (sources and generated files,
  entity page format, `profile_tool.py`, versions, terms, menu, error
  messages), since the RO-Crate skills cover the formats but not this
  Markdown-first approach, and agents struggled without it. AGENTS.md and
  every custom agent load it first; it is CC0 like the rest of the template.

- 2026-12-03: Entity pages are shown inside the specification, as the
  subsections of its Requirements section (an mkdocs hook,
  `hooks/entities.py`), not as pages of their own, so the specification reads
  as one document and the menu shows its outline, as the first Copilot
  test's hand-written page did. The files stay one per entity, as the source
  of the rules.

## First Copilot test (2026-12-03)

A copy of the template, `stain/ro-crate-test`, with the Jumpstart prompt
asking for a "Note taking Profile" (draft PR #1). Copilot (Claude Sonnet 5.5)
set up the repository as `DEVELOPMENT.md` describes, wrote a specification
with four classes, MASP rules, generated SHACL, an example and a fixture, in
36 turns. Rechecked outside the firewall: the example passes and the fixture
fails both `masp-validate` and rocrate-validator (85 of 88 checks passed, 3
skipped), and the SHACL regenerates identically. Findings, fixed above unless
noted:

- The firewall blocked `w3id.org` (RO-Crate context, for both validators),
  `unpkg.com` (mkdocs' mermaid plugin) and `api.github.com` (a Node tool).
  The agent validated copies with the context inlined, and said so.
- The `ro-crate` npm library behind `masp-validate` bundles only the
  RO-Crate 1.2 context, and when fetching another one fails it silently uses
  an empty context. TODO: report upstream (ro-crate-js and the MASP
  validator); the agent had to read the validator's source to find out.
- It had to edit `pages.yml` to drop the `template-dev/` markdownlint glob;
  the globs are now in `.markdownlint-cli2.jsonc`.
- It chose `BioSample` (Bioschemas, outside the RO-Crate context) and said
  so. Profiles will often need terms from Bioschemas or elsewhere: the terms
  and vocabulary phases should give agents a pattern for that.

## Second Copilot test (2026-12-03)

A new copy, `stain/ro-crate-test-2`, made after the Markdown shapes, with
Pages and the Copilot allowlist set first, and the *setup-profile* agent
chosen in the Agents tab (draft PR #1, about 6 minutes). Unlike the
Jumpstart box, the agent asked for what it needed (ORCID, namespace) before
working. It set up a hello world profile ("Hello", for shopping lists made
while watching TV), changed only the shape's prose, ran `generate`, and
reported `check`, `validate` (example passes, fixture fails both
validators), markdownlint and `mkdocs build --strict` as passing, with no
firewall warning. Rechecked outside: all pass. It marked the GitHub Pages
base and the example ORCID it was given (ORCID's own example identifier) as
`TODO:`s, and reminded about Pages and the allowlist. Fixed in the template
afterwards: a stale comment in `mkdocs.yml` naming scripts that no longer
exist.

The README's steps (Pages, allowlist, then the agent from the Copilot icon in
the Agents tab's prompt box) are the recommended start.

## Known problems

- **NovaCrate cannot load a profile from its GitHub Pages address**
  (2026-12-03, found with `stain/ro-crate-test`; wpsld loads it). Loading
  <https://stain.github.io/ro-crate-test/> fails with "Content-negotiation
  request failed"; loading the crate's file directly,
  <https://stain.github.io/ro-crate-test/ro-crate-metadata.json>, works.
  Cause, from NovaCrate's `lib/core/profiles/impl/CrateResolver.ts` (commit
  `d86104c`): its content negotiation sends
  `Accept: application/ld+json;profile=https://w3id.org/ro/crate`, which is
  not a CORS-safelisted header value (the `:`), so the browser sends a
  preflight `OPTIONS`; GitHub Pages answers it with 405 (plain GETs get
  `Access-Control-Allow-Origin: *`), `fetch` throws, and NovaCrate stops
  instead of trying its fallback (`ro-crate-metadata.json` next to the
  address). Its Signposting step reads only HTTP `Link` headers, which
  GitHub Pages cannot send, not the `<link rel="describedby">` in our pages.
  - TODO: report to <https://github.com/kit-data-manager/NovaCrate>: treat a
    failed preflight like a non-OK response and fall back; read
    `<link rel="describedby" profile="https://w3id.org/ro/crate">` from HTML.
  - TODO (template): the w3id `.htaccess` answers a preflight with a
    redirect, which browsers reject; answer `OPTIONS` with 200 and CORS
    headers, if w3id allows it, and test on Apache.
  - TODO (template, decide): NovaCrate's fallback looks for
    `ro-crate-metadata.json` next to the address, but the Profile Crate is at
    `<version>/profile/ro-crate-metadata.json`. Moving it to
    `<version>/ro-crate-metadata.json` would make the version folder the
    crate, with the specification inside it.

## Open questions

- Start from Eli's template (fork or merge into it) or keep this repository,
  taking ideas from it; agree one profile IRI convention with Eli either way.
  The name `eScienceLab/ro-crate-profile-template` is taken by Eli's.
- Markdown shape files as the source of the rules, generating MASP (see
  [Eli's template and a Markdown-first approach](#elis-template-and-a-markdown-first-approach)),
  instead of MASP edited by hand.
- Mkdocs or Jekyll, if starting from Eli's template.
- Name and home of this repository (GitHub organisation).
- Template mechanics: [copier](https://copier.readthedocs.io/) (can update
  existing profiles from the template) or a GitHub template repository plus a
  setup script.
- Commit generated spreadsheets, or build them only (SHACL: committed).
- Slash or hash term IRIs; terms page generated from the terms crate or written
  by hand and checked.
- How to keep the vendored `masp_to_shacl.py` in step with ro-crate-skills.
- Whether to keep `mkdocs build --strict` (added in the template; Five Safes
  builds without it).

## Where to copy from

In [stain/Five-Safes-RO-Crate](https://github.com/stain/Five-Safes-RO-Crate),
branch `1.0` (the ARP files are only in this fork; the rest is also in
`eScienceLab/Five-Safes-RO-Crate`):

Already copied (2026-12-03): `pages.yml` (generalised), `mkdocs.yml` (emptied
nav and Signposting), `overrides/main.html`, `.markdownlint-cli2.jsonc`,
`docs/stylesheets/extra.css`, `requirements.txt`, `.gitattributes`,
`masp/profile-text.md` (generalised) and `masp/fix_xlsx_sync.py` (now
`scripts/`).

| What | Path |
|---|---|
| Site build, rules pages, SHACL, previews, Pages deploy | `.github/workflows/pages.yml` |
| mkdocs configuration with `exclude_docs` and `extra.signposting` | `mkdocs.yml` |
| Signposting `<link>`s | `overrides/main.html` |
| markdownlint configuration | `.markdownlint-cli2.jsonc` |
| Rules page templates | `masp/*-text.md` |
| Spreadsheet sync fix | `masp/fix_xlsx_sync.py` |
| Updating the Profile Crates, SHACL commands | `README.md`, section "Updating the Profile Crates" |
| Fixtures and how to run them | `tests/masp/` and its `README.md` |
| Core Profile Crate with MASP rules | `docs/ro-crate-metadata.json` |
| A module's Profile Crate | `docs/modules/statistical-output-checking/` |
| The ARP Profile Crate: version-less terms, SKOS mappings, standards register, IRI regex | `docs/modules/agent-resource-package/` |
| Two ARP examples, minimal and full | `docs/modules/agent-resource-package/example-minimal/`, `example/` |
