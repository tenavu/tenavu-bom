# Release

How a version of `tenavu-bom`, `tenavu-platform-bom` and `tenavu-app-parent` reaches Maven Central. The three
share one semantic version. The runtime is not in the number: it is the property `app.runtime`. `1.x` is for Mule
4.9 LTS; the next runtime LTS starts a new major.

## Before a release

A version on Maven Central cannot be changed, and every release uses a slot of the monthly limit of the whole
organization (see "Maven Central publishing limits"). So everything that can be proved without publishing is proved
first; the registry is an archive, not a test environment. The process for any open source package of ours is in
the owner's vault, "Publicar um pacote open source"; for this repository:

1. **Design first.** The names a consumer writes (coordinates, properties) are seen in a diff by the approver
   before there is a version.
2. **Install the candidate, do not publish it.** `mvn -s <public settings> clean install` puts the three POMs in
   the local repository (a Nexus or a SNAPSHOT does the same for a team).
3. **Real consumers against it.** `tenavu-examples` (its MUnit tests, on Mule CE) and an application that takes the
   parent only by its coordinates, with an empty `settings.xml` and an empty local repository.
4. **CI builds a version that is on no repository.** `scripts/check-snapshot-build.py` does it: a parent found only
   because its version is on Maven Central fails there.
5. **Release only with 1 to 4 green.** Fixes pile up on `main` and the release pull request is merged on purpose;
   `ci:`, `docs:`, `build:` and `chore:` commits make no release. Before merging it, read what else is pending and
   could go in the same version.
6. **After the release,** the consumers move to the published version in a commit that makes no release.

## The flow

1. Commits to `main` follow Conventional Commits. `main` keeps the next version as `X.Y.Z-SNAPSHOT`; nobody
   edits it by hand. `fix:` moves the patch, `feat:` the minor, a breaking change the major. The first one is
   1.0.0 (`initial-version`).
2. release-please keeps one release pull request open. Check in it that `tenavu.bom.version`, in
   `tenavu-platform-bom/pom.xml`, and the parent's version in `tenavu-app-parent/pom.xml` are the version being
   released.
3. Merging it makes the tag `vX.Y.Z` and the GitHub release. The tag starts `release.yml`:
   - `gate`: the tag is the version of the three POMs and of `tenavu.bom.version`, is on `main`, and the checks
     required on `main` are green on that commit;
   - `publish`: in the environment `maven-central` (its reviewer approves), signs and uploads, and waits until
     the Central Portal reports the bundle valid. The owner then opens
     [Deployments](https://central.sonatype.com/publishing/deployments) and presses Publish, or Drop. After a Drop, running the workflow again uploads the same commit; a fix needs a new
     version, because the tag does not move.

A version on Maven Central cannot be removed or replaced. A mistake is fixed by a new version.

Locally, `mvn clean verify -Ptenavu-release -Dgpg.skip -pl tenavu-bom,tenavu-platform-bom,tenavu-app-parent` checks that the release profile builds. Do not run
`deploy` locally.

## Maven Central publishing limits

Source: [Maven Central publishing limits](https://central.sonatype.org/publish/maven-central-publishing-limits/),
read 2026-12-17. The page is the authority; check it before relying on a number here.

- Three monthly metrics, per organization (all its namespaces): file count, release size and release count. A
  release counts every file: POMs, signatures, checksums, sources and javadoc.
- The limits are hard thresholds on the calendar month; each month starts fresh. The page does not publish the
  thresholds: the Usage Center of the Central Portal is the source of truth and shows warnings before
  enforcement.
- Going over starts a 30-day grace period. If it ends still over the limit, a release that would stay over is
  refused (only for that metric and scope); what is already published stays. Two months in a row under the
  limits reset the grace period.
- The page states no per-deployment, per-file or per-namespace cap and no publishing rate limit.
- A higher limit or a longer grace period is asked by email to central-support@sonatype.com before the release
  that would cross it (namespace, organization, project, publishing pattern, why).
- Commercial artifacts need a paid Publisher Pro subscription from 2026-10-01, whatever the volume. If
  Sonatype classes one of these artifacts as commercial, the exemption is asked at the same address.

For this repository: a release is three small POMs, so volume is low. Cancelled or dropped uploads are not a
release, but do not retry uploads in a loop.

## First release only

release-please labels the first release pull request `autorelease: snapshot` instead of `autorelease: pending`,
so merging it makes no tag. Before the merge, check the label and, if it is `snapshot`, replace it with
`autorelease: pending`. If it was already merged, relabel the merged pull request and re-run the failed
`release-please` run of the merge commit: it then makes the tag and the release. The pull request
`release X.Y.(Z+1)-SNAPSHOT` that follows is the normal next-development bump.

## Forcing a version

`Release-As: X.Y.Z` forces the next version, but release-please reads it only as a footer of the commit message:
the last lines, one `Key: value` per line, with no other paragraph after them. A pull request description ends with
the attribution line of the tool that wrote it, which makes `Release-As` an ordinary paragraph and release-please
ignores it (it did on 1.1.0, which came out as 1.0.1). Put it in the squash message, in the footer block:

```text
Part of SW-444
Release-As: 1.1.0
Co-Authored-By: ...
```

Check the version in the release pull request title before merging it.

## One-time setup (owner)

The namespace `com.tenavu`, the Central token, the signing key and the App `tenavu-logger-release` are the
family's and exist.

1. Install the App `tenavu-logger-release` on this repository (organization settings, GitHub Apps, Configure).
2. The two environments and their branch and tag policies:

   ```bash
   gh api -X PUT repos/tenavu/tenavu-bom/environments/release-please \
     -F 'deployment_branch_policy[protected_branches]=false' -F 'deployment_branch_policy[custom_branch_policies]=true'
   gh api -X POST repos/tenavu/tenavu-bom/environments/release-please/deployment-branch-policies -f name=main -f type=branch
   gh api -X PUT repos/tenavu/tenavu-bom/environments/maven-central \
     -F 'reviewers[][type]=User' -F 'reviewers[][id]=446185' \
     -F 'deployment_branch_policy[protected_branches]=false' -F 'deployment_branch_policy[custom_branch_policies]=true'
   gh api -X POST repos/tenavu/tenavu-bom/environments/maven-central/deployment-branch-policies -f name='v*' -f type=tag
   ```

3. In `release-please`: the variable `RELEASE_APP_CLIENT_ID` (the App's client ID) and the secret
   `RELEASE_APP_PRIVATE_KEY`.

   ```bash
   gh variable set RELEASE_APP_CLIENT_ID --env release-please -R tenavu/tenavu-bom
   ```

   ```bash
   set -o pipefail; op read 'op://tenavu/GitHub App - tenavu-logger-release/tenavu-logger-release.2026-12-06.private-key.pem' | gh secret set RELEASE_APP_PRIVATE_KEY --env release-please -R tenavu/tenavu-bom
   ```

4. In `maven-central`: the secrets `CENTRAL_USERNAME`, `CENTRAL_PASSWORD`, `GPG_PRIVATE_KEY` and
   `GPG_PASSPHRASE`, from the items of the vault `tenavu`, each with
   `op read '<reference>' | gh secret set <NAME> --env maven-central -R tenavu/tenavu-bom`.
5. A ruleset for the tags `v*`, as in the connector repositories: only the App creates them, nobody moves or
   deletes one.
6. The switches, last: `RELEASE_PLEASE_ENABLED` and then `MAVEN_CENTRAL_PUBLISH`, both `true`.

   ```bash
   gh variable set RELEASE_PLEASE_ENABLED --body true -R tenavu/tenavu-bom
   ```

   ```bash
   gh variable set MAVEN_CENTRAL_PUBLISH --body true -R tenavu/tenavu-bom
   ```
