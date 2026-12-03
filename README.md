# RO-Crate MASP profile template

A template, in preparation, for writing [RO-Crate](https://www.researchobject.org/ro-crate/)
profiles as a Markdown specification together with a Profile Crate whose
[MASP](https://github.com/Language-Research-Technology/ro-crate-masp) rules
generate SHACL shapes for [rocrate-validator](https://github.com/crs4/rocrate-validator),
rules pages and previews, published with mkdocs on GitHub Pages. It comes
ready for coding agents, with instructions in [AGENTS.md](AGENTS.md) and the
[RO-Crate skills](https://github.com/stain/ro-crate-skills) committed in
`.agents/skills/`.

It has the mkdocs setup, the GitHub Actions workflow and the agent setup, but
no example profile yet: see [template-dev/PLAN.md](template-dev/PLAN.md) for
what is planned.

## Starting a profile

1. **Create the repository**: *Use this template → Create a new repository*
   above. Leave *Jumpstart your project with Copilot* empty.
2. **Enable GitHub Pages** in the new repository: *Settings → Pages → Build
   and deployment → Source: GitHub Actions*. The site then shows the
   template's hello world profile.
3. **Let Copilot reach the RO-Crate context**, if you will use Copilot:
   *Settings → Copilot → Internet access → Copilot in the cloud → Custom
   allowlist*, add `w3id.org`, `www.researchobject.org` and `unpkg.com`,
   and save. Without them the validators cannot run in Copilot's session.
4. **Fill in the profile's details**, in under a minute: open the new
   repository's **Actions** tab, choose **Set up profile**, click **Run
   workflow**, and fill in the form: the profile's name, a one-sentence
   description, the authors (`Name https://orcid.org/...`, separated by
   `;`), the licence and, optionally, the base of its IRIs and a short token.
   It sets up the repository as your profile, with a working "hello world"
   draft (one requirement on the root data entity, an example and a
   fixture, all validated), commits it and rebuilds the site.
5. **Write the profile**, by hand (see [DEVELOPMENT.md](DEVELOPMENT.md),
   "Describing entities") or with Copilot: in the **Agents** tab, choose the
   **add-entity** agent (Copilot icon in the prompt box) and describe a kind
   of entity in your crates, such as *a lab note: a file with a name, the
   date it was taken and the person who took it; it should say which
   samples it is about*. Use **add-property** to add or change a property
   of an entity the profile already describes.

Instead of steps 4 and 5, Copilot's *setup-profile* agent can do the whole
setup from a description, asking for what it needs (this takes a few
minutes):

   1. Open the new repository's **Agents** tab (or the Agents icon to the
      right of *Go to file* on its *Code* tab).
   2. In the prompt box, check that the new repository is selected.
   3. Click the **Copilot icon** in the prompt box to open the agent menu,
      and choose **setup-profile**. If it is missing, refresh the page.
   4. Describe the profile and start the task, for example:

      ```text
      Profile: <name>, for RO-Crates that <describe>. Authors: <name>, <ORCID>.
      Licence: Apache-2.0. Base: https://<owner>.github.io/<repository>/,
      token <short-name>.
      ```

   Copilot works on a branch and opens a draft pull request with the
   profile's first draft, which you review and merge. Instead of the Agents
   tab, you can open an issue with the same text, assign it to *Copilot*,
   and choose *setup-profile* in the dialog. In the Copilot CLI, use
   `/agent`.

Or, in a clone of the repository: `python scripts/setup_profile.py --name ...`
(see `--help`). To set up the profile by hand instead, follow "Starting a new profile" in
[DEVELOPMENT.md](DEVELOPMENT.md).

[DEVELOPMENT.md](DEVELOPMENT.md) also explains working with coding agents
(Copilot on GitHub or locally, Claude Code), building and checking, GitHub
Pages and releases. It stays in the new repository, while this README is
replaced by the profile's own.

## Licence

This template is dedicated to the public domain under [CC0 1.0](LICENSE),
apart from the files listed below: profiles made from it may use any licence. For a profile's
specification and Profile Crate we suggest the
[Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0), as the
RO-Crate specification uses.

These files keep the licences of their sources (see [NOTICE](NOTICE)):

- `scripts/masp_to_shacl.py` and the `ro-crate-*` agent skills in `.agents/skills/`,
  copied from [ro-crate-skills](https://github.com/stain/ro-crate-skills):
  [Apache License 2.0](LICENSES/Apache-2.0.txt).
- `scripts/fix_xlsx_sync.py` and `docs/stylesheets/extra.css`, copied from
  [Five Safes RO-Crate](https://github.com/eScienceLab/Five-Safes-RO-Crate):
  [MIT License](LICENSES/MIT.txt).
