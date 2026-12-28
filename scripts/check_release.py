"""Check that downloaded release files are exactly the approved ones before they are published to PyPI.

Run from a checkout of the release tag: python scripts/check_release.py --tag v0.10.0 --dist <folder>
Changes nothing. Exits 0 only when every check passes.
"""

import argparse
from email.parser import BytesParser
import hashlib
from pathlib import Path
import re
import sys
import tarfile
import tomllib
import zipfile

ROOT = Path(__file__).resolve().parents[1]
NAME = "specfactory"
MARKER = "assets/BUNDLE_VERSION"


def release_section(notes, version):
    """Return the RELEASING.md section for this version, or an empty string."""
    match = re.search(
        rf"^## v{re.escape(version)} Release Notes$(.*?)(?=^## |\Z)", notes, re.MULTILINE | re.DOTALL
    )
    return match[1] if match else ""


def recorded_hashes(section):
    """Return {"wheel": hash, "sdist": hash}, keeping only kinds recorded exactly once."""
    found = {}
    for kind in ("wheel", "sdist"):
        values = re.findall(rf"^- SHA-256 {kind}: `([0-9a-f]{{64}})`\.$", section, re.MULTILINE)
        if len(values) == 1:
            found[kind] = values[0]
    return found


def read_archive(path, version):
    """Return the metadata, bundle marker and package version stored inside a wheel or sdist."""
    if path.suffix == ".whl":
        with zipfile.ZipFile(path) as archive:
            parts = [archive.read(name) for name in (
                f"{NAME}-{version}.dist-info/METADATA", f"{NAME}/{MARKER}", f"{NAME}/__init__.py")]
    else:
        base = f"{NAME}-{version}"
        with tarfile.open(path) as archive:
            parts = [archive.extractfile(f"{base}/{name}").read() for name in (
                "PKG-INFO", f"src/{NAME}/{MARKER}", f"src/{NAME}/__init__.py")]
    metadata, marker, source = parts
    return BytesParser().parsebytes(metadata), marker.decode().strip(), source.decode()


def check(tag, dist, root=ROOT):
    """Return a list of problems; an empty list means the files may be published."""
    match = re.fullmatch(r"v(\d+\.\d+\.\d+)", tag)
    if not match:
        return [f"{tag!r} is not a release tag such as v0.10.0"]
    version = match[1]
    problems = []

    project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    if (project["name"], project["version"]) != (NAME, version):
        problems.append(f"pyproject.toml is {project['name']} {project['version']}, not {NAME} {version}")

    section = release_section((root / "RELEASING.md").read_text(encoding="utf-8"), version)
    verification = section.partition("### Candidate Verification")[2]
    hashes = recorded_hashes(verification)
    if set(hashes) != {"wheel", "sdist"}:
        problems.append(f"RELEASING.md does not record one wheel and one sdist SHA-256 for v{version}")
    if "**PASS**" not in verification or "**FAIL" in verification:
        problems.append(f"RELEASING.md does not record passing candidate verification for v{version}")

    files = {"wheel": f"{NAME}-{version}-py3-none-any.whl", "sdist": f"{NAME}-{version}.tar.gz"}
    if not Path(dist).is_dir():
        return [*problems, f"{dist} is not a folder"]
    present = sorted(path.name for path in Path(dist).iterdir())
    if present != sorted(files.values()):
        return [*problems, f"expected only {sorted(files.values())}, found {present}"]
    for kind, name in files.items():
        path = Path(dist) / name
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != hashes.get(kind):
            problems.append(f"{name}: SHA-256 {actual} is not the recorded one")
        try:
            metadata, marker, source = read_archive(path, version)
        except (KeyError, AttributeError, OSError, UnicodeError, zipfile.BadZipFile, tarfile.TarError) as error:
            problems.append(f"{name}: could not be read ({type(error).__name__}: {error})")
            continue
        if (metadata["Name"], metadata["Version"]) != (NAME, version):
            problems.append(f"{name}: its metadata is {metadata['Name']} {metadata['Version']}")
        if marker != f"{NAME}-{version}":
            problems.append(f"{name}: its bundle marker is {marker!r}")
        if f'__version__ = "{version}"' not in source:
            problems.append(f"{name}: its package version is not {version}")
    return problems


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tag", required=True)
    parser.add_argument("--dist", required=True, type=Path)
    arguments = parser.parse_args(argv)
    problems = check(arguments.tag, arguments.dist)
    for problem in problems:
        print(f"[FAIL] {problem}")
    if problems:
        print("Do not publish these files.")
        return 1
    print(f"[PASS] The files match the approved {NAME} {arguments.tag} release.")
    for path in sorted(arguments.dist.iterdir()):
        print(f"  {hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
