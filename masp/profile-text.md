# TODO profile name and version: machine-actionable rules

These pages are generated from the [MASP](https://github.com/Language-Research-Technology/ro-crate-masp) rules in the profile's [Profile Crate](../ro-crate-metadata.json). The [profile specification](../../index.html) is normative; the rules restate its requirements for validators, editors and this documentation.

## Reading the rules

- Each class rule describes one kind of entity and names the schema.org or other type it specialises. MASP chooses class rules by `@type` only, never by `additionalType`.
- A property with a minimum count of 1 is required. A property with no minimum is suggested: the specification's SHOULD and MAY requirements, and requirements that only apply in some cases. Each rule's description states the full requirement.
- A property with no range accepts any value. A range that is a value constraint, such as a regular expression for any IRI, matches IRIs that need not be described in the RO-Crate.

## Checking an RO-Crate

```sh
npx --yes --package @crate-works/ro-crate-masp-validator@0.1.0 masp-validate crate/ro-crate-metadata.json profile/ro-crate-metadata.json
```

The validator reports class counts only: an entity that fails its property rules is not counted, so a problem with an entity can appear as an error about the entity that should reference it. Use `--json` to see the property errors. For stricter checks, with a message for each entity that breaks a rule, use the SHACL shapes generated from these rules with [rocrate-validator](https://github.com/crs4/rocrate-validator): `rocrate-validator validate --extra-profiles-path shacl -p <token>-<version> crate/`.

${rules.all}

## Value lists

${rules.allItemLists}
