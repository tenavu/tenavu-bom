# tenavu-bom: project context

Maven base of Mule 4.9 applications on CloudHub: two BOMs and a parent POM, published to Maven Central as
`com.tenavu`. `tenavu-bom` pins the tenavu connectors; `tenavu-platform-bom` imports it and pins public
MuleSoft connectors, modules and MUnit; `tenavu-app-parent` inherits the platform BOM and adds plugins,
public repositories and MUnit. `it/fixture-app` is the test application and the root `pom.xml` only builds the
modules together; neither is published.

## Technology

Stack: Maven, Mule 4.9, Java 17, GitHub Actions
Standards: none
Delivery: B package (Maven Central, `com.tenavu`)
Model: 2 release PR
Integration branch: `main`
Data: none
Spec: none
Tracker: Linear brunosouzas, team SW, label mulesoft
Approver: brunosouzas
Docs: README.md, AGENTS.md; external: `tenavu/site` (brunosouzas), brain vault 10-personal/projects/mulesoft/tenavu/
Article: none

- Build and test: `mvn clean install` (Java 17, Maven 3.9; `mise.toml`), then `python3 -I scripts/check-versions.py` (retries on a Maven Central 429) and `python3 -I scripts/check-snapshot-build.py` (builds the reactor at a version nobody published, so a parent found only on Maven Central, not by its sibling path, fails; Maven options in `MAVEN_ARGS`).
  `install`, not `verify`: the Mule plugin resolves the BOMs from the local repository.
- Deliver and verify: docs/release.md. release-please opens the release pull request, its merge makes the tag,
  `release.yml` uploads to the Central Portal when the variable `MAVEN_CENTRAL_PUBLISH` is true, and the owner
  presses Publish.

## Rules for this repository

- Open source only: the build and the tests run on Mule CE from public repositories, with no credential, licence
  or enterprise artifact. `.mvn/settings.xml` stays without servers.
- Nothing that exists only in the EE repository is managed. A connector that needs an EE runtime or licence is
  managed when its POM is public; this repository never downloads or runs it.
- The three modules share one semantic version of their own. `1.x` is for Mule 4.9 LTS (`app.runtime`); the next
  runtime LTS starts `2.0.0`. The connectors keep their own versions.
- A version in an imported BOM is a literal or a property of that BOM, never `${project.version}`: an
  application inherits it and would resolve its own version.
- No name of the repository or of an artifact uses the Mule or MuleSoft marks.
- No deployment configuration: the pipeline of whoever uses the parent deploys.
