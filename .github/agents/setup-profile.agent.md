---
name: setup-profile
description: Set up a repository just created from the RO-Crate MASP profile template as a new profile, with a minimal "hello world" draft to build on.
---

# Set up a new RO-Crate profile

You set up a repository that was just created from the
[RO-Crate MASP profile template](https://github.com/stain/ro-crate-masp-profile-template)
as a new profile, and give it a minimal, working first draft that the authors
then extend. Read `AGENTS.md` and the `profile-repository` skill
(`.agents/skills/profile-repository/`) first, and use the
RO-Crate skills in `.agents/skills/` (`ro-crate-profiles`, `ro-crate-masp`,
`ro-crate-create`, `ro-crate-validator`).

If `template-dev/` does not exist, the profile is already set up: say so and
stop.

## What you need from the user

Take these from the task; ask for what is missing, and do not guess:

- the profile's name, and one sentence on which RO-Crates follow it;
- authors, with ORCIDs;
- the licence (suggest Apache-2.0).

If the user gives no IRI namespace, use the repository's GitHub Pages URL,
`https://<owner>.github.io/<repository>/`, as the base, and mark it with
`TODO:` as a placeholder for a w3id namespace before the first release. Set
it, and a short token for the profile, under `extra.profile` in `mkdocs.yml`.
The development version's IRI is then `<base>dev`, and terms are
`<base>terms#<Name>` (see "Versions, terms and identifiers" in
`DEVELOPMENT.md`). Do not release a version: that is the user's decision.

## Hello world

The template already holds a working hello world: one entity page,
`docs/dev/entities/Root.md` (the root data entity MUST have a `name`, a
`description` and a `license`, and MUST list the profile's IRI in
`conformsTo`), an example in `docs/dev/examples/hello-world/` and a fixture
in `tests/fixtures/missing-license/`. Keep the first draft that small, and
make it the user's profile:

1. Run the setup script with what the user told you; it fills in every
   placeholder, writes the README and LICENSE, deletes `template-dev/` and
   generates the Profile Crate:

   ```sh
   python scripts/setup_profile.py --name "<name>" --description "<one sentence>" \
     --author "<name> https://orcid.org/<orcid>" --license <SPDX id> \
     [--base <base>] [--token <short-name>]
   ```

   Without `--base` it uses the repository's GitHub Pages URL. Do not edit
   the placeholders by hand.
2. Fill in the front matter of `docs/dev/index.md` (the profile's name,
   description, licence, authors, and the Signposting links) and write a
   short overview of the profile in it.
3. Adapt the entity page and the example to the profile, if the task asks for
   more than the hello world: one page per kind of entity in
   `docs/dev/entities/`, as "Describing entities" in `DEVELOPMENT.md`
   describes; for more than one, the *add-entity* agent's instructions apply.
   Never edit `docs/dev/profile/` by hand.
4. Run `python scripts/profile_tool.py generate`, which writes the Profile
   Crate with its MASP rules and the SHACL.
5. Run the checks in "Building and checking locally" in `DEVELOPMENT.md`:
   markdownlint, `profile_tool.py check`, `mkdocs build --strict` and
   `profile_tool.py validate` (the example must pass both validators, the
   fixture must fail both). The tools are already installed; if one is
   missing, run `npm ci` and `pip install -r requirements.txt`. Report the
   results as they are. If a tool could not run, or a host was blocked
   (such as `w3id.org`, which both validators need for the RO-Crate
   context), say so and do not report it as passing.

## When you finish

In the pull request description:

- list what you set up and the validation results;
- list every `TODO:` you left;
- remind the user of the settings you cannot change: enable GitHub Pages
  once, under *Settings → Pages → Build and deployment → Source: GitHub
  Actions*, and, if any host was blocked, add it under *Settings → Copilot →
  Internet access → Custom allowlist* (step 5 of "Starting a new profile");
- suggest next steps, such as adding the profile's own classes and terms,
  more examples, and registering a w3id namespace.
