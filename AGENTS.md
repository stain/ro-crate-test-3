# Agent card

Instructions for coding agents working in this repository. Read this first.
[DEVELOPMENT.md](DEVELOPMENT.md) has the setup, build, branch, publishing and
release steps; keep it in step when they change.

## What this repository is

An [RO-Crate](https://www.researchobject.org/ro-crate/) profile, made from the
[MASP profile template](https://github.com/stain/ro-crate-masp-profile-template):
a Markdown specification built with mkdocs and published on GitHub Pages, and
a Profile Crate whose MASP rules are the single source for SHACL shapes,
rules pages and validation.

First find out which situation you are in:

- **A new profile, not set up yet**: the folder `template-dev/` exists and
  `git remote get-url origin` is not `stain/ro-crate-masp-profile-template`.
  The repository was just created from the template. Set it up with
  `python scripts/setup_profile.py` (see `--help` and "Starting a new
  profile" in DEVELOPMENT.md), which fills in the placeholders, writes the
  README and LICENSE and deletes `template-dev/`. Ask the user for what the profile is about, its name,
  authors (with ORCIDs), licence and IRI namespace, unless the task already
  says; do not guess them. Then write the profile as asked; without other
  instructions, make the minimal "hello world" draft described in
  `.github/agents/setup-profile.agent.md`. You cannot change repository
  settings: remind the user, in your reply or pull request, to enable GitHub
  Pages and the Copilot firewall allowlist (steps 4 and 5 of "Starting a new
  profile").
- **A profile**: no `template-dev/` folder. Work on the profile; the template
  plan does not apply.
- **The template itself**: the remote is
  `stain/ro-crate-masp-profile-template`. See
  [Maintaining the template](#maintaining-the-template).

## Skills to load

**First, always: `profile-repository`**
(`.agents/skills/profile-repository/SKILL.md`). It explains how this
repository works: which files are sources and which are generated, the
format of entity pages, `profile_tool.py`, versions, terms, the menu, and
what common errors mean. It is part of the template: keep it in step with
DEVELOPMENT.md when the way of working changes. Agents that do not load
skills from `.agents/skills/` (such as Claude Code) should read that file
directly.

The other skills, from [ro-crate-skills](https://github.com/stain/ro-crate-skills)
release v0.3.2, are also in `.agents/skills/` (Claude Code: install the
plugin instead). Never edit them there; update them with the
`gh skill install` command in DEVELOPMENT.md. Load them by task, before
acting:

| Task | Skill |
|---|---|
| Anything in this repository: entity pages, `profile_tool.py`, terms, examples, releases | `profile-repository` |
| Profile Crates, `conformsTo`, profile IRIs, `isProfileOf` | `ro-crate-profiles` |
| MASP rules, `masp-validate`, `masp_to_shacl.py`, `generate-masp-docs` | `ro-crate-masp` |
| Writing or editing `ro-crate-metadata.json` (examples, fixtures) | `ro-crate-create` |
| Checking crates, reading validator output | `ro-crate-validator` |
| What the RO-Crate specification requires or allows | `ro-crate-spec` |
| Differences between RO-Crate 1.2 and 1.3 | `ro-crate-compatibility` |
| Choosing tools, previews (`rochtml`), editors | `ro-crate-tools` |
| Releases, DOIs, Zenodo deposits, Signposting | `ro-crate-publish`, `ro-crate-deposit` |
| Fetching another crate or profile by its IRI | `ro-crate-retrieve` |
| Workflow or run crates (examples about workflows) | `ro-crate-workflows` |

Without skills, read the RO-Crate 1.3 specification and the
[MASP profile documentation](https://github.com/Language-Research-Technology/ro-crate-masp)
before changing rules.

## Ground rules

- The entity pages (`docs/dev/entities/*.md`, see "Describing entities" in
  DEVELOPMENT.md) and the profile metadata in the front matter of
  `docs/dev/index.md` are the source. The Profile Crate with its MASP rules,
  the SHACL and the terms page are generated from them with
  `python scripts/profile_tool.py generate`: never edit generated files
  (Profile Crate, SHACL, terms page, rules pages, previews) by hand.
- After changing an entity page, the profile metadata, a term or an example, run
  `generate`, then the checks in
  DEVELOPMENT.md ("Building and checking locally"): markdownlint,
  `profile_tool.py check`, `mkdocs build --strict`, and
  `profile_tool.py validate` (both validators on every example and fixture). Report failures as they are; if a check could not run,
  or the network blocked a host it needs, say so instead of reporting
  success. A run on a temporary, altered copy (such as with the context
  inlined) is only an indication: say that is what you did.
- The tools are pinned in `package.json` (run them with `npx --no-install`)
  and `requirements.txt`; do not install other versions.
- The site's menu comes from `docs/.nav.yml` and `docs/dev/.nav.yml`, which
  pick up released versions by pattern; entity pages are shown inside the
  specification (`hooks/entities.py`). Do not add pages to `mkdocs.yml`.
- Work in `docs/dev/`, the development version. Never change a released
  version, `docs/<version>/`: fixes go into the next release. Release only
  when the user asks, with `python scripts/profile_tool.py release <version>`.
- Terms, in `docs/terms/ro-crate-metadata.json`, are version-less and never
  change meaning; deprecate, do not remove (see "Versions, terms and
  identifiers" in DEVELOPMENT.md). Regenerate the terms page after changing
  them.
- Check external facts before writing them: DOIs, standard versions, schema
  `$id`s, licences, vocabulary terms. Do not invent identifiers, authors,
  licences or versions; ask, or leave a clearly marked `TODO:`.
- Pin tool versions; the MASP tools are prototypes (npm 0.1.0).
- Licences: content written for a profile (specification, Profile Crate,
  terms, examples) takes the profile's licence, Apache-2.0 unless its authors
  chose another. The files listed in `NOTICE` keep their own licences: keep
  their SPDX headers and the `NOTICE` entries.
- `scripts/masp_to_shacl.py` is vendored from ro-crate-skills: report bugs
  there, and keep the release noted in its header.

## Maintaining the template

Only in `stain/ro-crate-masp-profile-template`:

- Read [template-dev/PLAN.md](template-dev/PLAN.md), which says what has been
  decided and what to do next; record each decision in its Decisions section.
- The template itself is CC0 1.0, apart from the files in `NOTICE`. Do not
  copy text from elsewhere into it without checking it can be CC0.
- Keep the root files (this card, DEVELOPMENT.md, docs/) written for someone
  working on a profile; what is only about building the template goes in
  `template-dev/`. The root README.md describes the template and is replaced
  by `template-dev/README-profile.md` in a profile: keep the two in step.
- Fix bugs in `scripts/masp_to_shacl.py` in ro-crate-skills too.
