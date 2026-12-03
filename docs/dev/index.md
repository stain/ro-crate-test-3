---
# The profile's metadata, from which the Profile Crate is generated
profile:
  name: "Test profile 2"
  description: "RO-Crates about Ice cream shops and their menus"
  license: {id: "http://spdx.org/licenses/Apache-2.0", name: "Apache License 2.0"}
  authors:
    - {name: "Stian Soiland-Reyes", id: "https://orcid.org/0000-0001-9842-9718"}
date: 2026-12-03
version: dev
status: draft
permalink: https://stain.github.io/ro-crate-test-3/dev
signposting:
  - {rel: describedby, href: profile/ro-crate-metadata.json, type: application/ld+json, profile: 'https://w3id.org/ro/crate'}
  - {rel: cite-as, href: 'https://stain.github.io/ro-crate-test-3/dev'}
  - {rel: license, href: 'http://spdx.org/licenses/Apache-2.0'}
  - {rel: author, href: 'https://orcid.org/0000-0001-9842-9718'}
  - {rel: type, href: 'https://schema.org/CreativeWork'}
  - {rel: type, href: 'https://schema.org/AboutPage'}
---

# Test profile 2

## Overview

This profile describes ice cream shops and their menus in
[RO-Crate 1.3](https://w3id.org/ro/crate/1.3). The root dataset refers to
one or more shops, each with a structured menu; menus may also list items.

## Using the profile

A crate that follows this version of the profile lists its IRI, shown at the
top of this page, in the `conformsTo` of its root dataset, and meets the
requirements below. The key words MUST, SHOULD and MAY are to be interpreted
as described in [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119).

## Requirements

Each kind of entity a crate has is described below, with the properties it
MUST, SHOULD or MAY have. The same requirements are available as
machine-readable rules, in the
<a href="profile/ro-crate-metadata.json">Profile Crate</a>
(<a href="profile/rules/">rules</a>,
<a href="profile/ro-crate-preview.html">preview</a>).

<!-- entities -->

## Terms

The profile's own terms are listed on the [terms](../terms/index.md) page;
all other types and properties are from schema.org and the RO-Crate 1.3
context unless stated otherwise.

## Validation

Check a crate against this version with
[rocrate-validator](https://github.com/crs4/rocrate-validator), using the
SHACL shapes in `profile/shacl/`, or with
[masp-validate](https://github.com/crate-works/ro-crate-masp-validator),
using the Profile Crate.

## Examples

- [Ice cream shop example](examples/hello-world/ro-crate-metadata.json)
  (<a href="examples/hello-world/ro-crate-preview.html">preview</a>):
  a fictional shop with a menu and an item.
- [Minimal shop](examples/minimal/ro-crate-metadata.json)
  (<a href="examples/minimal/ro-crate-preview.html">preview</a>):
  a shop and menu without optional details.
