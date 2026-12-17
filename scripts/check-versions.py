#!/usr/bin/env python3
"""T1: every version the BOMs manage is in a public repository, without a credential.

It asks for the first byte of each managed artifact's POM and downloads no JAR.
"""
import concurrent.futures
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

REPOSITORIES = (
    "https://repo.maven.apache.org/maven2",
    "https://repository.mulesoft.org/releases",
    "https://maven.anypoint.mulesoft.com/api/v3/maven",
)
BOMS = ("tenavu-bom/pom.xml", "tenavu-platform-bom/pom.xml")
NS = {"m": "http://maven.apache.org/POM/4.0.0"}


def managed(path):
    root = ET.parse(path).getroot()
    properties = {
        child.tag.split("}")[1]: child.text
        for child in root.find("m:properties", NS)
        if isinstance(child.tag, str)
    }
    for dependency in root.findall("m:dependencyManagement/m:dependencies/m:dependency", NS):
        group, artifact, version = (
            re.sub(
                r"\$\{([^}]+)\}",
                lambda m: properties[m.group(1)],
                dependency.findtext(f"m:{tag}", "", NS),
            )
            for tag in ("groupId", "artifactId", "version")
        )
        # tenavu-bom itself is built here; its release publishes it.
        if artifact != "tenavu-bom":
            yield group, artifact, version


def find(coordinates):
    group, artifact, version = coordinates
    path = f"{group.replace('.', '/')}/{artifact}/{version}/{artifact}-{version}.pom"
    errors = []
    for repository in REPOSITORIES:
        request = urllib.request.Request(f"{repository}/{path}", headers={"Range": "bytes=0-0"})
        for attempt in range(5):
            try:
                with urllib.request.urlopen(request, timeout=30):
                    return coordinates, None
            except urllib.error.HTTPError as error:
                errors.append(f"{repository} {error.code}")
                # Maven Central answers 429 when many checks run at once, and a 5xx now and then: wait and ask
                # again. Any other status (a 404 is the real answer) is final.
                if error.code != 429 and error.code < 500:
                    break
                time.sleep(2**attempt)
            except OSError as error:
                errors.append(f"{repository} {error}")
    return coordinates, "; ".join(errors)


def main():
    wanted = [entry for bom in BOMS for entry in managed(bom)]
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        missing = [(c, why) for c, why in pool.map(find, wanted) if why]
    for coordinates, why in missing:
        print("missing:", ":".join(coordinates), "-", why)
    print(f"{len(wanted) - len(missing)} of {len(wanted)} managed versions found")
    sys.exit(1 if missing or not wanted else 0)


if __name__ == "__main__":
    main()
