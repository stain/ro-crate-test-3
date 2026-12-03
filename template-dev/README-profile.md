# TODO: profile name

TODO: one paragraph on what this RO-Crate profile is for: which RO-Crates
follow it, who makes them and who uses them.

- Home page: TODO: the base IRI, such as `https://w3id.org/<profile>/`,
  listing the released versions and the terms (published from `docs/` on
  GitHub Pages)
- Development version: [`docs/dev/`](docs/dev/index.md), with its entity pages in
  [`docs/dev/entities/`](docs/dev/entities/) and the generated
  [Profile Crate](docs/dev/profile/ro-crate-metadata.json)
- Terms: [`docs/terms/`](docs/terms/ro-crate-metadata.json)
- Authors: TODO: names and ORCIDs

## Using the profile

An RO-Crate follows this profile by listing the IRI of one of its released
versions in the `conformsTo` of its root dataset, and meeting that version's
requirements. Check a crate with the validators described in the
specification.

## Contributing

[DEVELOPMENT.md](DEVELOPMENT.md) explains how to build and check the
profile, work with coding agents, publish it and release a version. Coding
agents start with [AGENTS.md](AGENTS.md).

## Licence

TODO: the profile's licence, such as: The specification, Profile Crate,
terms and examples are licensed under the
[Apache License 2.0](LICENSE).

This repository was made from the
[RO-Crate MASP profile template](https://github.com/stain/ro-crate-masp-profile-template)
(CC0 1.0). These files keep the licences of their sources (see
[NOTICE](NOTICE)):

- `scripts/masp_to_shacl.py` and the `ro-crate-*` agent skills in `.agents/skills/`,
  copied from [ro-crate-skills](https://github.com/stain/ro-crate-skills):
  [Apache License 2.0](LICENSES/Apache-2.0.txt).
- `scripts/fix_xlsx_sync.py` and `docs/stylesheets/extra.css`, copied from
  [Five Safes RO-Crate](https://github.com/eScienceLab/Five-Safes-RO-Crate):
  [MIT License](LICENSES/MIT.txt).
