#!/usr/bin/env python3
"""T2b: the reactor builds at a version that is not on Maven Central.

The build of a release finds its own parents and BOMs on Maven Central, because that version is already there, so
it cannot tell a parent resolved by path from one resolved by coordinates. A SNAPSHOT, or the next release before
it is published, is on no repository: it builds only when every parent has the path of its sibling POM. This
copies the tree, gives all of it a version nobody published and runs `mvn install` there, into a local repository
of its own, so nothing is left in ~/.m2. Maven options for the run (a settings file, say) go in MAVEN_ARGS.
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
FAKE = "0.0.1-ci-SNAPSHOT"
NS = {"m": "http://maven.apache.org/POM/4.0.0"}


def main():
    current = ET.parse(ROOT / "tenavu-bom/pom.xml").getroot().findtext("m:version", "", NS)
    if not current:
        sys.exit("cannot read the version of tenavu-bom/pom.xml")
    with tempfile.TemporaryDirectory() as work:
        copy = pathlib.Path(work) / "tenavu-bom"
        shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "target", "node_modules"))
        changed = 0
        for pom in copy.rglob("pom.xml"):
            text = pom.read_text()
            # Only the versions that are this release's: the parent, the project and tenavu.bom.version.
            new = text.replace(f"<version>{current}</version>", f"<version>{FAKE}</version>")
            new = re.sub(r"(<tenavu\.bom\.version>)[^<]*(</tenavu\.bom\.version>)", rf"\g<1>{FAKE}\g<2>", new)
            if new != text:
                pom.write_text(new)
                changed += 1
        if not changed:
            sys.exit(f"no POM carries {current}: the script no longer matches the repository")
        print(f"building {changed} POMs at {FAKE} (was {current})", flush=True)
        sys.exit(subprocess.run(["mvn", "-B", "-ntp", f"-Dmaven.repo.local={pathlib.Path(work) / 'repo'}", "clean", "install"], cwd=copy).returncode)


if __name__ == "__main__":
    main()
