"""Set up a repository made from the template as a new profile, in one step.

Usage, from the repository root:

  python scripts/setup_profile.py --name "Note taking Profile" \\
      --description "An RO-Crate profile for lab notes taken while working with biological samples." \\
      --author "Stian Soiland-Reyes https://orcid.org/0000-0001-9842-9718" \\
      [--author ...] [--license Apache-2.0] [--base https://w3id.org/<profile>/] [--token note-taking]

It fills in the template's placeholders (mkdocs.yml, the landing page, the
specification's front matter, the terms crate, the hello world example and
fixture, the rules page heading, the w3id files), writes the profile's README
and LICENSE, deletes template-dev/, and regenerates the Profile Crate, SHACL
and terms page. Without --base, the base is the repository's GitHub Pages URL,
https://<owner>.github.io/<repository>/, taken from the git remote; without
--token, the repository's name. The same runs from the "Set up profile"
workflow in GitHub Actions. See DEVELOPMENT.md, "Starting a new profile".
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLACEHOLDER_BASE = "https://example.org/TODO-profile/"
TEMPLATE_REPOSITORY = "stain/ro-crate-masp-profile-template"
LICENSES = {  # SPDX identifier: name; a text in LICENSES/<id>.txt becomes LICENSE
    "Apache-2.0": "Apache License 2.0",
    "MIT": "MIT License",
    "CC0-1.0": "Creative Commons Zero v1.0 Universal",
    "CC-BY-4.0": "Creative Commons Attribution 4.0 International",
    "BSD-3-Clause": 'BSD 3-Clause "New" or "Revised" License',
}


def repository():
    """owner/repository from the git remote origin, if on GitHub."""
    url = subprocess.run(["git", "remote", "get-url", "origin"], cwd=ROOT,
                         capture_output=True, text=True).stdout.strip()
    match = re.search(r"github\.com[:/]([^/]+)/([^/]+?)(?:\.git)?/?$", url)
    return f"{match.group(1)}/{match.group(2)}" if match else None


def parse_author(text):
    match = re.match(r"^(.*?)\s*<?(https://orcid\.org/\d{4}-\d{4}-\d{4}-\d{3}[\dX])>?$", text.strip())
    if match:
        return {"name": match.group(1).strip(" ,"), "id": match.group(2)}
    return {"name": text.strip()}


def edit(path, *pairs, regex=False):
    path = ROOT / path
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if regex:
            text, n = re.subn(old, lambda m: new, text, count=1, flags=re.M)
        else:
            n = text.count(old)
            text = text.replace(old, new)
        if not n:
            sys.exit(f"{path.relative_to(ROOT)}: did not find {old!r}; was the profile already set up?")
    path.write_text(text, encoding="utf-8")


def license_text(license_id, license_name, license_iri):
    local = ROOT / "LICENSES" / f"{license_id}.txt"
    if local.exists():
        return local.read_text(encoding="utf-8")
    url = f"https://raw.githubusercontent.com/spdx/license-list-data/main/text/{license_id}.txt"
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            return response.read().decode("utf-8")
    except OSError:
        print(f"warning: could not download {url}; LICENSE needs the text")
        return f"TODO: put the text of the {license_name} here ({license_iri}).\n"


def yaml_str(value):
    return json.dumps(value, ensure_ascii=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--name", required=True, help="the profile's name")
    parser.add_argument("--description", required=True, help="one sentence: which RO-Crates follow the profile")
    parser.add_argument("--author", action="append", default=[], help='"Name https://orcid.org/..."; repeat for each')
    parser.add_argument("--license", default="Apache-2.0", help="SPDX identifier (default Apache-2.0)")
    parser.add_argument("--base", help="base of the profile's IRIs, ending in / (default: the GitHub Pages URL)")
    parser.add_argument("--token", help="short name for SHACL folders and rocrate-validator (default: repository name)")
    parser.add_argument("--repository", help="owner/repository on GitHub (default: from the git remote)")
    args = parser.parse_args()

    if not (ROOT / "template-dev").exists():
        sys.exit("template-dev/ does not exist: this profile is already set up")
    repo = args.repository or repository()
    if repo == TEMPLATE_REPOSITORY:
        sys.exit("this is the template itself: run the setup in a repository made from it")
    if not args.base and not repo:
        sys.exit("give --base, or --repository owner/repository")
    owner, name = repo.split("/") if repo else (None, None)
    base = args.base or f"https://{owner.lower()}.github.io/{name}/"
    if not base.endswith("/"):
        base += "/"
    token = args.token or re.sub(r"[^a-z0-9-]+", "-", (name or args.name).lower()).strip("-")
    authors = [parse_author(a) for a in args.author]
    license_id = args.license
    license_iri = f"http://spdx.org/licenses/{license_id}"
    license_name = LICENSES.get(license_id, license_id)
    site = f"https://{owner.lower()}.github.io/{name}/" if repo else base

    # mkdocs.yml
    edit("mkdocs.yml",
         (r"^# TODO: set the profile's name.*\n", ""),
         (r"^site_name: .*$", f"site_name: {yaml_str(args.name)}"),
         (r"^site_description: .*$", f"site_description: {yaml_str(args.description)}"),
         (r"^# repo_url: .*$", f"repo_url: https://github.com/{repo}" if repo else "# repo_url: TODO"),
         (r"^    # TODO: the base of the profile's IRIs.*\n(    #.*\n)*?(?=    # Versions)",
          "    # the base of the profile's IRIs, ending in \"/\": a w3id namespace, such as\n"
          "    # https://w3id.org/<profile>/, or until one is registered the GitHub Pages URL.\n"),
         (r"^    # TODO: a short name.*$", "    # a short name, used for the SHACL folders and by rocrate-validator"),
         (r"^    token: TODO-profile$", f"    token: {token}"),
         regex=True)

    # the placeholder base, everywhere it occurs
    for path in [*(ROOT / "docs").rglob("*"), *(ROOT / "tests").rglob("*"), ROOT / "mkdocs.yml"]:
        if path.is_file() and path.suffix in {".md", ".json", ".yml", ".yaml"}:
            text = path.read_text(encoding="utf-8")
            if PLACEHOLDER_BASE in text:
                path.write_text(text.replace(PLACEHOLDER_BASE, base), encoding="utf-8")

    # the specification's front matter and heading
    author_lines = "".join(
        f"    - {{name: {yaml_str(a['name'])}" + (f", id: {yaml_str(a['id'])}" if a.get("id") else "") + "}\n"
        for a in authors) or '    - {name: "TODO: name", id: "https://orcid.org/TODO"}\n'
    edit("docs/dev/index.md",
         (r'^  name: "TODO: profile name"$', f"  name: {yaml_str(args.name)}"),
         (r'^  description: "TODO: one sentence on which RO-Crates follow this profile\."$',
          f"  description: {yaml_str(args.description)}"),
         (r'^  license: .*$', f"  license: {{id: {yaml_str(license_iri)}, name: {yaml_str(license_name)}}}"),
         (r'^  authors:\n(    - .*\n)+', "  authors:\n" + author_lines),
         (r"^  - \{rel: license, href: .*\}$",
          f"  - {{rel: license, href: '{license_iri}'}}"
          + "".join(f"\n  - {{rel: author, href: '{a['id']}'}}" for a in authors if a.get("id"))),
         (r"^# TODO: profile name$", f"# {args.name}"),
         regex=True)

    # the landing page
    edit("docs/index.md",
         ("# TODO: profile name", f"# {args.name}"),
         ("TODO: one paragraph on what this RO-Crate profile is for.", args.description))

    # the terms crate
    edit("docs/terms/ro-crate-metadata.json",
         ('"name": "TODO: profile name terms"', f'"name": {json.dumps(args.name + " terms")}'),
         ("Terms defined by the TODO profile.", json.dumps(f"Terms defined by {args.name}.")[1:-1]),
         ("http://spdx.org/licenses/Apache-2.0", license_iri),
         ('"name": "Apache License 2.0"', f'"name": {json.dumps(license_name)}'))

    # the example and the fixture name the profile
    for crate in ["docs/dev/examples/hello-world/ro-crate-metadata.json",
                  "tests/fixtures/missing-license/ro-crate-metadata.json"]:
        edit(crate, ('"TODO: profile name, development version"', json.dumps(f"{args.name}, development version")))

    # the rules page heading
    edit("masp/profile-text.md",
         ("# TODO profile name and version: machine-actionable rules", f"# {args.name}: machine-actionable rules"))

    # the w3id files: the GitHub Pages site they redirect to
    if repo:
        for path in ["w3id/.htaccess", "w3id/README.md"]:
            edit(path, ("OWNER.github.io/REPOSITORY", f"{owner.lower()}.github.io/{name}"))
        edit("w3id/README.md", ("github.com/OWNER/REPOSITORY", f"github.com/{repo}"),
             ("TODO: the profile's name, as an RO-Crate profile, published at",
              f"{args.name}, an RO-Crate profile, published at"))

    # the README, from the profile README of the template
    readme = (ROOT / "template-dev" / "README-profile.md").read_text(encoding="utf-8")
    author_text = ", ".join(f"{a['name']} (<{a['id']}>)" if a.get("id") else a["name"] for a in authors)
    readme = readme.replace("# TODO: profile name", f"# {args.name}")
    readme = re.sub(r"TODO: one paragraph on what this RO-Crate profile is for: which RO-Crates\n"
                    r"follow it, who makes them and who uses them\.", args.description, readme)
    readme = re.sub(r"- Home page: TODO: the base IRI, such as `https://w3id\.org/<profile>/`,\n"
                    r"  listing the released versions and the terms",
                    f"- Home page: <{base}>, listing the released versions and the terms", readme)
    readme = readme.replace("- Authors: TODO: names and ORCIDs", f"- Authors: {author_text or 'TODO: names and ORCIDs'}")
    readme = re.sub(r"TODO: the profile's licence, such as: The specification, Profile Crate,\n"
                    r"terms and examples are licensed under the\n\[Apache License 2\.0\]\(LICENSE\)\.",
                    f"The specification, Profile Crate, terms and examples are licensed under the\n"
                    f"[{license_name}](LICENSE).", readme)
    (ROOT / "README.md").write_text(readme, encoding="utf-8")

    # the LICENSE: the template's own is CC0 1.0; other texts from LICENSES/ or the SPDX list
    if license_id != "CC0-1.0":
        (ROOT / "LICENSE").write_text(license_text(license_id, license_name, license_iri), encoding="utf-8")

    shutil.rmtree(ROOT / "template-dev")

    subprocess.run([sys.executable, str(ROOT / "scripts" / "profile_tool.py"), "generate"], cwd=ROOT, check=True)
    print(f"""Set up {args.name!r}: base {base}, token {token}, licence {license_id}.
Left for you: the profile's overview in docs/dev/index.md, its entity pages in docs/dev/entities/,
the example in docs/dev/examples/, and (before the first release) a w3id namespace
(DEVELOPMENT.md, "Permanent identifiers"). Enable GitHub Pages: Settings, Pages,
Source: GitHub Actions{f" (the site: {site})" if repo else ""}.""")


if __name__ == "__main__":
    main()
