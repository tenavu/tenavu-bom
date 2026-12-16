# Release

How a version of `tenavu-bom`, `tenavu-platform-bom` and `tenavu-app-parent` reaches Maven Central. The three
share one semantic version. The runtime is not in the number: it is the property `app.runtime`. `1.x` is for Mule
4.9 LTS; the next runtime LTS starts a new major.

## The flow

1. Commits to `main` follow Conventional Commits. `main` keeps the next version as `X.Y.Z-SNAPSHOT`; nobody
   edits it by hand. `fix:` moves the patch, `feat:` the minor, a breaking change the major. The first one is
   1.0.0 (`initial-version`).
2. release-please keeps one release pull request open. Check in it that `tenavu-bom.version`, in
   `tenavu-platform-bom/pom.xml`, and the parent's version in `tenavu-app-parent/pom.xml` are the version being
   released.
3. Merging it makes the tag `vX.Y.Z` and the GitHub release. The tag starts `release.yml`:
   - `gate`: the tag is the version of the three POMs and of `tenavu-bom.version`, is on `main`, and the checks
     required on `main` are green on that commit;
   - `publish`: in the environment `maven-central` (its reviewer approves), signs and uploads, and waits until
     the Central Portal reports the bundle valid. The owner then opens
     [Deployments](https://central.sonatype.com/publishing/deployments) and presses Publish, or Drop. After a Drop, running the workflow again uploads the same commit; a fix needs a new
     version, because the tag does not move.

A version on Maven Central cannot be removed or replaced. A mistake is fixed by a new version.

Locally, `mvn clean verify -Ptenavu-release -Dgpg.skip -pl tenavu-bom,tenavu-platform-bom,tenavu-app-parent` checks that the release profile builds. Do not run
`deploy` locally.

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
