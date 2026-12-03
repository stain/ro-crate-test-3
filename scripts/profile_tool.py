"""Generate, release, check and validate the profile.

Usage, from the repository root:

  python scripts/profile_tool.py generate           # Profile Crate, SHACL and terms page of docs/dev/
  python scripts/profile_tool.py release <version>  # freeze docs/dev/ as docs/<version>/
  python scripts/profile_tool.py check              # the release checks, run in CI
  python scripts/profile_tool.py validate           # examples must pass, fixtures must fail

The profile's IRI base and token are read from extra.profile in mkdocs.yml.
The development version lives in docs/dev/ with IRI <base>dev; each release is
a frozen copy in docs/<version>/ with IRI <base><version>; terms are in
docs/terms/ro-crate-metadata.json with IRIs <base>terms#<Name>, the same for
every version.

In each version folder, the sources are index.md (the specification, with the
profile's metadata in its front matter) and entities/*.md (one kind of entity each, with
a properties table); profile/ro-crate-metadata.json (the Profile Crate with
its MASP rules) and profile/shacl/ are generated from them. See DEVELOPMENT.md.
"""
import datetime
import filecmp
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
DEV = DOCS / "dev"
FIXTURES = ROOT / "tests" / "fixtures"
TERMS_CRATE = DOCS / "terms" / "ro-crate-metadata.json"
TERMS_PAGE = DOCS / "terms" / "index.md"
LANDING = DOCS / "index.md"
RELEASES_MARKER = '<!-- releases: "scripts/profile_tool.py release" adds each release here, newest first -->'
VERSION_RE = re.compile(r"^\d+(\.\d+)*([-+][0-9A-Za-z.-]+)?$")
TEXT_SUFFIXES = {".md", ".json", ".jsonld", ".html", ".ttl", ".txt", ".csv", ".tsv", ".yml", ".yaml"}

RO_CRATE = "https://w3id.org/ro/crate/1.3"
MASP = "https://language-research-technology.github.io/ro-crate-masp/profiles/ro-crate-masp/profile-crate/#profile"
SCHEMA = "http://schema.org/"
PROF_ROLE = "http://www.w3.org/ns/dx/prof/role/"
PRIMITIVES = {"text": "Text", "date": "Date", "datetime": "DateTime", "number": "Number",
              "integer": "Integer", "boolean": "Boolean", "url": "URL"}
LEVELS = ("MUST", "SHOULD", "MAY")
ANY_IRI = "/^[a-z][a-z0-9+.-]*:/i"

errors, warnings = [], []


class EntityError(Exception):
    pass


def yaml_load(text):
    import yaml  # installed with mkdocs

    class Loader(yaml.SafeLoader):
        pass
    # tolerate tags such as !ENV or !!python/name in mkdocs.yml
    Loader.add_multi_constructor("", lambda loader, suffix, node: None)
    return yaml.load(text, Loader=Loader)


def config():
    """extra.profile from mkdocs.yml: base (ending in /) and token."""
    cfg = yaml_load((ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
    profile = (cfg.get("extra") or {}).get("profile") or {}
    base, token = profile.get("base"), profile.get("token")
    if not base or not base.endswith("/") or not token:
        sys.exit("mkdocs.yml: extra.profile needs base (ending in /) and token")
    return base, token


def as_list(value):
    return value if isinstance(value, list) else [] if value is None else [value]


def ref(value):
    return value.get("@id") if isinstance(value, dict) else value


def graph(path):
    return json.loads(Path(path).read_text(encoding="utf-8")).get("@graph", [])


def dump(data):
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def terms_in(entities, base):
    prefix = base + "terms#"
    return {e["@id"]: e for e in entities if str(e.get("@id", "")).startswith(prefix)}


def versions():
    """Released version folders in docs/, oldest first."""
    found = [p.name for p in DOCS.iterdir() if p.is_dir() and VERSION_RE.match(p.name)]
    return sorted(found, key=lambda v: [int(x) if x.isdigit() else x for x in re.split(r"[.+-]", v)])


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def front_matter(path):
    """(front matter as a dict, body lines) of a Markdown file."""
    text = path.read_text(encoding="utf-8")
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}, text.splitlines()
    return yaml_load(match.group(1)) or {}, text[match.end():].splitlines()


# --- entities: Markdown to MASP rules -------------------------------------------

def load_context(folder):
    """Prefixes and term IRIs from entities/context.yaml; anything else is schema.org."""
    path = folder / "entities" / "context.yaml"
    data = yaml_load(path.read_text(encoding="utf-8")) if path.exists() else {}
    return (data or {}).get("prefixes") or {}, (data or {}).get("terms") or {}


def resolve(term, prefixes, terms):
    """The IRI of a term as written in a crate (Dataset, conformsTo, bioschemas:BioSample)."""
    term = terms.get(term, term)
    if re.match(r"^https?://", term):
        return term
    if ":" in term:
        prefix, local = term.split(":", 1)
        if prefix == "schema":
            return SCHEMA + local
        if prefix not in prefixes:
            raise EntityError(f"unknown prefix in {term!r}: add it to entities/context.yaml")
        return prefixes[prefix] + local
    return SCHEMA + term


def cells(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def plain(cell):
    return cell.replace("`", "").strip()


def parse_count(text):
    text = plain(text) or "0..*"
    match = re.fullmatch(r"(\d+)(?:\.\.(\d+|\*))?", text)
    if not match:
        raise EntityError(f"count {text!r} is not like 1, 0..1, 1..* or 0..*")
    low = int(match.group(1))
    high = match.group(2) if match.group(2) is not None else match.group(1)
    return low, None if high == "*" else int(high)


def parse_entity(path):
    meta, body = front_matter(path)
    entity = {"file": path.name, "key": meta.get("class") or path.stem, "types": as_list(meta.get("types")),
             "root": bool(meta.get("root")), "count": meta.get("count"), "properties": []}
    if not entity["types"]:
        raise EntityError(f"{path.name}: front matter needs types, such as [Dataset]")
    starts = [n for n, line in enumerate(body) if line.startswith("# ")]
    if not starts:
        raise EntityError(f"{path.name}: needs a '# <name>' heading")
    entity["name"] = body[starts[0]][2:].strip()
    paragraph = []
    for line in body[starts[0] + 1:]:
        if line.startswith("#") or line.startswith("|"):
            break
        if line.strip():
            paragraph.append(line.strip())
        elif paragraph:
            break
    entity["description"] = " ".join(paragraph)
    in_table, header = False, None
    for line in body:
        if re.match(r"^##\s+Properties\s*$", line):
            in_table = True
            continue
        if in_table and line.startswith("#"):
            break
        if not (in_table and line.startswith("|")):
            continue
        row = cells(line)
        if header is None:
            header = [c.lower() for c in row]
            if header[:4] != ["property", "level", "count", "value"]:
                raise EntityError(f"{path.name}: the Properties table's columns must start "
                                 "Property | Level | Count | Value")
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in row):
            continue
        row += [""] * (5 - len(row))
        prop, level, count, value, description = row[:5]
        level = plain(level).upper()
        if level not in LEVELS:
            raise EntityError(f"{path.name}: {plain(prop)}: level {level!r} is not MUST, SHOULD or MAY")
        try:
            low, high = parse_count(count)
        except EntityError as e:
            raise EntityError(f"{path.name}: {plain(prop)}: {e}") from None
        if level == "MUST" and low < 1:
            raise EntityError(f"{path.name}: {plain(prop)}: a MUST property needs a count of at least 1")
        entity["properties"].append({"key": plain(prop), "level": level, "min": low, "max": high,
                                    "value": value.strip(), "description": description.strip()})
    return entity


def parse_value(text, entity, entities, prefixes, terms, profile_iri):
    """rangeIncludes entries and PropertyValue entities for a Value cell."""
    ranges, values = [], []
    for part in [p.strip() for p in re.split(r"\s+or\s+", text) if p.strip()]:
        link = re.fullmatch(r"\[[^\]]*\]\(([^)#]+\.md)\)", part)
        literal = plain(part)
        if link:
            target = Path(link.group(1)).name
            if target not in entities:
                raise EntityError(f"{entity['file']}: links to {target}, which is not an entity page")
            ranges.append({"@id": f"#class_{entities[target]['key']}"})
        elif literal.lower() in PRIMITIVES:
            ranges.append({"@id": SCHEMA + PRIMITIVES[literal.lower()]})
        elif literal.lower() == "this profile":
            values.append({"name": "This profile's IRI", "value": {"@id": profile_iri}})
        elif literal.lower() == "any iri":
            values.append({"name": "Any IRI", "value": ANY_IRI})
        elif re.fullmatch(r"<[^>]+>", literal):
            values.append({"name": literal[1:-1], "value": {"@id": resolve(literal[1:-1], prefixes, terms)}})
        elif re.fullmatch(r"/.+/[a-z]*", literal):
            values.append({"name": f"Pattern {literal}", "value": literal})
        elif re.fullmatch(r'".*"', literal):
            values.append({"name": literal, "value": literal[1:-1]})
        else:
            raise EntityError(f"{entity['file']}: value {part!r} is not a type (text, date, ...), a link to "
                             "an entity page, 'this profile', 'any IRI', <IRI>, \"literal\" or /regex/")
    return ranges, values


def masp_rules(folder, profile_iri):
    """The MASP rule entities generated from folder/entities/*.md."""
    prefixes, terms = load_context(folder)
    entities = {p.name: parse_entity(p) for p in sorted((folder / "entities").glob("*.md"))}
    rules = []
    for entity in entities.values():
        key = entity["key"]
        class_id = f"#class_{key}"
        types = [{"@id": resolve(t, prefixes, terms)} for t in entity["types"]]
        rule = {"@id": class_id, "@type": "rdfs:Class", "rdfs:label": entity["types"][-1],
                "name": entity["name"], "prov:specializationOf": types[0] if len(types) == 1 else types}
        if entity["description"]:
            rule["rdfs:comment"] = entity["description"]
        if entity["count"]:
            low, high = parse_count(str(entity["count"]))
            if low:
                rule["sh:minCount"] = low
            if high is not None:
                rule["sh:maxCount"] = high
        elif entity["root"]:
            rule["sh:maxCount"] = 1
        rules.append(rule)
        if entity["root"]:
            rules += [
                {"@id": "#class_MetadataDescriptor", "@type": "rdfs:Class", "rdfs:label": "CreativeWork",
                 "name": "RO-Crate Metadata Descriptor",
                 "rdfs:comment": "The metadata descriptor, which identifies the root data entity.",
                 "prov:specializationOf": {"@id": SCHEMA + "CreativeWork"}, "sh:minCount": 1, "sh:maxCount": 1},
                {"@id": "#prop_id_MetadataDescriptor", "@type": "rdf:Property", "rdfs:label": "@id",
                 "domainIncludes": {"@id": "#class_MetadataDescriptor"},
                 "rangeIncludes": {"@id": "#value_metadata_id"}, "sh:minCount": 1, "sh:maxCount": 1},
                {"@id": "#value_metadata_id", "@type": "PropertyValue", "name": "Metadata descriptor identifier",
                 "value": "ro-crate-metadata.json", "sh:minCount": 1},
                {"@id": "#prop_about_MetadataDescriptor", "@type": "rdf:Property", "rdfs:label": "about",
                 "prov:specializationOf": {"@id": SCHEMA + "about"},
                 "domainIncludes": {"@id": "#class_MetadataDescriptor"},
                 "rangeIncludes": {"@id": class_id}, "sh:minCount": 1, "sh:maxCount": 1},
            ]
        for prop in entity["properties"]:
            name = "id" if prop["key"] == "@id" else re.sub(r"\W", "_", prop["key"])
            prop_id = f"#prop_{name}_{key}"
            ranges, values = parse_value(prop["value"], entity, entities, prefixes, terms, profile_iri)
            for n, value in enumerate(values, 1):
                value_id = f"#value_{name}_{key}" + (f"_{n}" if len(values) > 1 else "")
                rules.append({"@id": value_id, "@type": "PropertyValue", **value, "sh:minCount": 1})
                ranges.append({"@id": value_id})
            comment = prop["description"]
            if prop["level"] != "MUST":
                comment = f"{prop['level']}: {comment}" if comment else prop["level"]
            rule = {"@id": prop_id, "@type": "rdf:Property", "rdfs:label": prop["key"]}
            if prop["key"] != "@id":
                rule["prov:specializationOf"] = {"@id": resolve(prop["key"], prefixes, terms)}
            if comment:
                rule["rdfs:comment"] = comment
            rule["domainIncludes"] = {"@id": class_id}
            if ranges:
                rule["rangeIncludes"] = ranges[0] if len(ranges) == 1 else ranges
            if prop["level"] == "MUST":
                rule["sh:minCount"] = prop["min"]
            if prop["max"] is not None:
                rule["sh:maxCount"] = prop["max"]
            rules.append(rule)
    if not any(s["root"] for s in entities.values()):
        warnings.append(f"{folder.name}/entities: no entity page has root: true, so the profile "
                        "says nothing about the root data entity")
    return rules


# --- the Profile Crate -----------------------------------------------------------

def profile_crate(folder, version, base, token):
    """The Profile Crate of a version folder, from index.md's front matter and the entities."""
    meta, _ = front_matter(folder / "index.md")
    info = meta.get("profile") or {}
    iri = base + version
    for field in ("name", "description", "license"):
        if not info.get(field):
            raise EntityError(f"{folder.name}/index.md: front matter profile.{field} is missing")
    license_ = info["license"] if isinstance(info["license"], dict) else {"id": info["license"]}
    authors = [a if isinstance(a, dict) else {"name": a} for a in as_list(info.get("authors"))]
    author_ids = [a.get("id") or f"#author-{n}" for n, a in enumerate(authors, 1)]
    shacl = f"shacl/{token}/{version}/"
    rules = masp_rules(folder, iri)
    root = {
        "@id": iri, "@type": ["Dataset", "Profile"],
        "name": info["name"], "description": info["description"], "version": version,
        "datePublished": str(meta.get("date") or "TODO: set date in the front matter"),
        "license": {"@id": license_["id"]},
        "isProfileOf": {"@id": RO_CRATE}, "conformsTo": {"@id": MASP},
        "hasPart": [{"@id": shacl}],
        "hasResource": [{"@id": f"#has{r}"} for r in
                        ("Specification", "Guidance", "SpecializedSchema", "Validation", "ConformanceIndicators")],
    }
    if authors:
        root["author"] = [{"@id": i} for i in author_ids]
    entities = [
        {"@id": "ro-crate-metadata.json", "@type": "CreativeWork",
         "conformsTo": {"@id": RO_CRATE}, "about": {"@id": iri}},
        root,
        {"@id": RO_CRATE, "@type": ["CreativeWork", "Profile"], "name": "RO-Crate 1.3", "version": "1.3"},
        {"@id": MASP, "@type": ["CreativeWork", "Profile"], "name": "RO-Crate MASP Profile"},
        {"@id": license_["id"], "@type": "CreativeWork", "name": license_.get("name") or license_["id"]},
        *({"@id": i, "@type": "Person", "name": a.get("name", "TODO: name")} for i, a in zip(author_ids, authors)),
        {"@id": iri + "/", "@type": "CreativeWork", "name": f"{info['name']}, specification",
         "encodingFormat": "text/html"},
        {"@id": iri + "/profile/rules/", "@type": "CreativeWork", "name": f"{info['name']}, rules",
         "encodingFormat": "text/html"},
        {"@id": shacl, "@type": "Dataset", "name": "SHACL shapes for rocrate-validator",
         "description": f"Generated from the MASP rules; use with rocrate-validator -p {token}"
                        + ("" if version == "dev" else f"-{version}") + "."},
        {"@id": "#hasSpecification", "@type": "ResourceDescriptor", "name": "Specification",
         "hasRole": {"@id": PROF_ROLE + "specification"}, "hasArtifact": {"@id": iri + "/"}},
        {"@id": "#hasGuidance", "@type": "ResourceDescriptor", "name": "Rules documentation",
         "hasRole": {"@id": PROF_ROLE + "guidance"}, "hasArtifact": {"@id": iri + "/profile/rules/"}},
        {"@id": "#hasSpecializedSchema", "@type": "ResourceDescriptor", "name": "Specialized Schema Terms",
         "hasRole": {"@id": PROF_ROLE + "schema"}, "hasPart": [{"@id": r["@id"]} for r in rules]},
        {"@id": "#hasValidation", "@type": "ResourceDescriptor", "name": "SHACL shapes",
         "hasRole": {"@id": PROF_ROLE + "validation"}, "hasArtifact": {"@id": shacl}},
        {"@id": "#hasConformanceIndicators", "@type": "ResourceDescriptor",
         "hasRole": {"@id": "https://w3id.org/ro/conformance-indicators"}, "hasArtifact": {"@id": "#indicators"}},
        {"@id": "#indicators", "@type": "ItemList", "name": "Supported conformsTo identifiers",
         "itemListElement": [{"@id": iri}]},
        *rules,
    ]
    context = [RO_CRATE + "/context", {
        "@vocab": SCHEMA, "sh": "http://www.w3.org/ns/shacl#", "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
        "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#", "prov": "http://www.w3.org/ns/prov#"}]
    return {"@context": context, "@graph": entities}


def generate_shacl(crate, out_dir, token, version):
    # run from the crate's folder, so the generated files name it the same way wherever it is
    out_dir.mkdir(parents=True, exist_ok=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "masp_to_shacl.py"),
                    crate.name, str(out_dir.resolve()), "--token", token, "--version", version],
                   cwd=crate.parent, check=True, capture_output=True, text=True)


def generate_version(folder, version, base, token):
    """Write the Profile Crate and SHACL of a version folder from its sources."""
    crate = folder / "profile" / "ro-crate-metadata.json"
    crate.parent.mkdir(parents=True, exist_ok=True)
    crate.write_text(dump(profile_crate(folder, version, base, token)), encoding="utf-8")
    shutil.rmtree(folder / "profile" / "shacl", ignore_errors=True)
    generate_shacl(crate, folder / "profile" / "shacl", token, version)


# --- terms page -------------------------------------------------------------------

def render_terms_page(base):
    entities = graph(TERMS_CRATE)
    terms = terms_in(entities, base)
    term_set = next((e for e in entities if e.get("@id") == base + "terms"), {})
    lines = [
        "---",
        "signposting:",
        "  - {rel: describedby, href: ro-crate-metadata.json, type: application/ld+json, profile: 'https://w3id.org/ro/crate'}",
        f"  - {{rel: cite-as, href: '{base}terms'}}",
        "---",
        "",
        "<!-- Generated by scripts/profile_tool.py generate from ro-crate-metadata.json: do not edit -->",
        "",
        f"# {term_set.get('name', 'Terms')}",
        "",
    ]
    if term_set.get("description"):
        lines += [term_set["description"], ""]
    lines += [f"Each term's IRI is `{base}terms#<Name>`, the same in every version of the profile. "
              "The terms are also available as an [RO-Crate](ro-crate-metadata.json).", ""]
    if not terms:
        lines += ["No terms are defined yet.", ""]
    groups = [("Classes", "rdfs:Class"), ("Properties", "rdf:Property"), ("Other terms", None)]
    done = set()
    for title, rdf_type in groups:
        members = [t for t in terms.values() if t["@id"] not in done
                   and (rdf_type is None or rdf_type in as_list(t.get("@type")))]
        if not members:
            continue
        lines += [f"## {title}", ""]
        for t in sorted(members, key=lambda t: t["@id"].split("#", 1)[1].lower()):
            done.add(t["@id"])
            name = t["@id"].split("#", 1)[1]
            lines += [f'<a id="{name}"></a>', "", f"### {name}", "", f"IRI: `{t['@id']}`", ""]
            if t.get("description"):
                lines += [t["description"], ""]
            if t.get("owl:deprecated") is True:
                lines += ['!!! warning "Deprecated"', ""]
                note = t.get("skos:historyNote")
                replaced = [ref(r) for r in as_list(t.get("dct:isReplacedBy"))]
                text = " ".join(x for x in [
                    note,
                    ("Use " + ", ".join(f"[{r.split('#', 1)[-1]}](#{r.split('#', 1)[-1]})"
                                        if r.startswith(base + "terms#") else f"<{r}>"
                                        for r in replaced) + " instead.") if replaced else None,
                ] if x)
                lines += [f"    {text or 'This term should no longer be used.'}", ""]
    return "\n".join(lines).rstrip() + "\n"


# --- generate and release -----------------------------------------------------------

def cmd_generate():
    base, token = config()
    try:
        generate_version(DEV, "dev", base, token)
    except EntityError as e:
        sys.exit(f"error: {e}")
    if TERMS_CRATE.exists():
        TERMS_PAGE.write_text(render_terms_page(base), encoding="utf-8")
    for w in warnings:
        print(f"warning: {w}")
    print("Generated docs/dev/profile/ (Profile Crate and SHACL) and docs/terms/index.md")


def cmd_release(version):
    base, token = config()
    target = DOCS / version
    if not VERSION_RE.match(version):
        sys.exit(f"{version!r} is not a version number such as 0.1 or 1.0.0")
    if target.exists():
        sys.exit(f"docs/{version}/ already exists: a released version is never changed")
    if not DEV.is_dir():
        sys.exit("docs/dev/ does not exist")
    today = datetime.date.today().isoformat()
    # the Profile Crate and SHACL are generated again for the new version
    shutil.copytree(DEV, target, ignore=lambda d, names: ["profile"] if Path(d) == DEV else [])

    dev_iri = re.compile(re.escape(base + "dev") + r"(?![\w.-])")
    for path in target.rglob("*"):
        if path.is_file() and path.suffix in TEXT_SUFFIXES:
            text = path.read_text(encoding="utf-8")
            new = dev_iri.sub(base + version, text)
            if path == target / "index.md":
                new = re.sub(r"(?m)^version: dev$", f"version: '{version}'", new, count=1)
                new = re.sub(r"(?m)^status: .*$", f"status: released {today}", new, count=1)
                new = re.sub(r"(?m)^date: .*$", f"date: {today}", new, count=1)
            if new != text:
                path.write_text(new, encoding="utf-8")
    nav = target / ".nav.yml"
    if nav.exists():
        text = nav.read_text(encoding="utf-8")
        nav.write_text(re.sub(r"(?m)^title: .*$", f"title: Version {version}", text, count=1), encoding="utf-8")
    try:
        generate_version(target, version, base, token)
    except EntityError as e:
        shutil.rmtree(target)
        sys.exit(f"error: {e}")

    landing = LANDING.read_text(encoding="utf-8")
    if RELEASES_MARKER not in landing:
        sys.exit(f"docs/index.md lacks the line {RELEASES_MARKER!r}; add docs/{version}/ to it by hand")
    LANDING.write_text(landing.replace(
        RELEASES_MARKER, f"{RELEASES_MARKER}\n* [Version {version}]({version}/index.md), released {today}"),
        encoding="utf-8")

    print(f"""Froze docs/dev/ as docs/{version}/ (IRI {base}{version}) and listed it in docs/index.md.
Next:
  1. Review the diff, run the checks (DEVELOPMENT.md), and commit.
  2. git tag -a {version} -m "Version {version}" && git push origin main {version}
  3. Publish a GitHub release for the tag.""")


# --- checks -------------------------------------------------------------------------

def check_generated(base, token):
    """docs/dev/profile/ and the terms page must be what generate writes."""
    if TERMS_CRATE.exists() and (not TERMS_PAGE.exists()
                                 or TERMS_PAGE.read_text(encoding="utf-8") != render_terms_page(base)):
        errors.append("docs/terms/index.md is out of date: run python scripts/profile_tool.py generate")
    if not (DEV / "entities").is_dir():
        return
    with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
        copy = Path(tmp) / "dev"
        shutil.copytree(DEV, copy, ignore=lambda d, names: ["profile", "examples"] if Path(d) == DEV else [])
        try:
            generate_version(copy, "dev", base, token)
        except EntityError as e:
            errors.append(str(e))
            return
        stale = []

        def walk(c, prefix=""):
            stale.extend(prefix + n for n in c.left_only + c.right_only + c.diff_files)
            for name, sub in c.subdirs.items():
                walk(sub, f"{prefix}{name}/")
        walk(filecmp.dircmp(copy / "profile", DEV / "profile"))
        if stale:
            errors.append("docs/dev/profile/ is out of date with docs/dev/index.md and entities/: "
                          f"run python scripts/profile_tool.py generate ({', '.join(stale[:3])})")


def check_frozen(released):
    tags = set(git("tag", "--list").stdout.split())
    for version in released:
        if version not in tags:
            warnings.append(f"docs/{version}/ has no git tag {version} yet: tag the release commit")
            continue
        diff = git("diff", "--name-only", version, "--", f"docs/{version}")
        untracked = git("ls-files", "--others", "--exclude-standard", "--", f"docs/{version}")
        changed = (diff.stdout + untracked.stdout).split()
        if diff.returncode or changed:
            errors.append(f"released docs/{version}/ changed since tag {version}: "
                          + ", ".join(changed[:5]) + (" ..." if len(changed) > 5 else ""))
    for tag in tags:
        if VERSION_RE.match(tag) and tag not in released:
            errors.append(f"tag {tag} has no folder docs/{tag}/")


def check_landing(released):
    landing = LANDING.read_text(encoding="utf-8") if LANDING.exists() else ""
    for version in released:
        if f"({version}/index.md)" not in landing:
            errors.append(f"docs/index.md does not link to docs/{version}/index.md")


def check_terms_history(base, current):
    for tag in git("tag", "--list").stdout.split():
        if not VERSION_RE.match(tag):
            continue
        old = git("show", f"{tag}:docs/terms/ro-crate-metadata.json")
        if old.returncode:
            continue
        for iri, before in terms_in(json.loads(old.stdout).get("@graph", []), base).items():
            now = current.get(iri)
            if now is None:
                errors.append(f"term {iri} (in release {tag}) was removed: deprecate it instead")
                continue
            if set(as_list(before.get("@type"))) - set(as_list(now.get("@type"))):
                errors.append(f"term {iri} lost a type it had in release {tag}")
            if before.get("description") != now.get("description"):
                warnings.append(f"the definition of {iri} changed since release {tag}: "
                                "a term must not change meaning")
            if before.get("owl:deprecated") is True and now.get("owl:deprecated") is not True:
                warnings.append(f"term {iri} was deprecated in release {tag} and is no longer")


def check_terms(base):
    if not TERMS_CRATE.exists():
        return
    current = terms_in(graph(TERMS_CRATE), base)
    for iri, t in current.items():
        if t.get("owl:deprecated") is True and not (t.get("dct:isReplacedBy") or t.get("skos:historyNote")):
            errors.append(f"deprecated term {iri} needs dct:isReplacedBy or skos:historyNote")
    check_terms_history(base, current)
    used = re.compile(re.escape(base + "terms#") + r"[A-Za-z_][\w.-]*")
    for crate in DOCS.rglob("ro-crate-metadata.json"):
        if crate == TERMS_CRATE:
            continue
        for iri in sorted(set(used.findall(crate.read_text(encoding="utf-8")))):
            if iri not in current:
                errors.append(f"{crate.relative_to(ROOT)} uses {iri}, which is not in the terms crate")


def cmd_check():
    base, token = config()
    released = versions()
    check_generated(base, token)
    check_terms(base)
    check_frozen(released)
    check_landing(released)
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    print(f"Checked docs/dev/, {len(released)} released version(s) and the terms: "
          f"{len(errors)} error(s), {len(warnings)} warning(s)")
    sys.exit(1 if errors else 0)


# --- validation -----------------------------------------------------------------------

def cmd_validate():
    """Each example in docs/dev/examples/ must pass both validators, each fixture must fail."""
    _, token = config()
    profile = DEV / "profile"
    crates = [(p.parent, True) for p in sorted((DEV / "examples").glob("*/ro-crate-metadata.json"))]
    crates += [(p.parent, False) for p in sorted(FIXTURES.glob("*/ro-crate-metadata.json"))]
    masp = shutil.which("masp-validate", path=str(ROOT / "node_modules" / ".bin"))
    rocv = (shutil.which("rocrate-validator", path=str(Path(sys.executable).parent))
            or shutil.which("rocrate-validator"))
    if not masp or not rocv:
        sys.exit("needs masp-validate (npm ci) and rocrate-validator (pip install -r requirements.txt)")
    failures = 0
    for folder, should_pass in crates:
        name = folder.relative_to(ROOT)
        runs = {
            "masp-validate": subprocess.run([masp, str(folder / "ro-crate-metadata.json"),
                                             str(profile / "ro-crate-metadata.json")],
                                            capture_output=True, text=True),
            "rocrate-validator": subprocess.run([rocv, "validate", "--no-paging", "--extra-profiles-path",
                                                 str(profile / "shacl"), "-p", token, str(folder)],
                                                capture_output=True, text=True, stdin=subprocess.DEVNULL),
        }
        for tool, run in runs.items():
            passed = run.returncode == 0
            ok = passed == should_pass
            failures += not ok
            print(f"{'ok  ' if ok else 'FAIL'} {name}: {tool} {'passed' if passed else 'failed'}"
                  f"{'' if ok else ' (expected ' + ('pass' if should_pass else 'failure') + ')'}")
            if not ok:
                print("\n".join("    " + line for line in (run.stdout + run.stderr).strip().splitlines()[-15:]))
    if not crates:
        print("No examples in docs/dev/examples/ or fixtures in tests/fixtures/")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    match sys.argv[1:]:
        case ["generate"]:
            cmd_generate()
        case ["release", version]:
            cmd_release(version)
        case ["check"]:
            cmd_check()
        case ["validate"]:
            cmd_validate()
        case _:
            sys.exit(__doc__)
