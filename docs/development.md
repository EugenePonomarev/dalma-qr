# Build, tests and release

> Part of the [Dalma QR documentation](../README.md). Related: [Parity](parity.md) · [README](../README.md).

## Build

Use JDK 17 and Gradle 8.13. The repository includes the Gradle Wrapper:

```bash
./gradlew \
  :dalma-qr-core:jvmTest \
  :dalma-qr-core:testDebugUnitTest \
  :dalma-qr-core:jsBrowserTest \
  :dalma-qr-web:jsBrowserTest \
  :dalma-qr-android-view:testDebugUnitTest \
  :dalma-qr-compose:assembleDebug

./gradlew \
  :dalma-qr-core:apiCheck \
  :dalma-qr-android-view:apiCheck \
  :dalma-qr-compose:apiCheck \
  :dalma-qr-web:verifyJsNpmPackage \
  :dalma-qr-web:packJsPackage
npm --prefix tests/web-typescript test
./gradlew checkVersionedDocs
```

The TypeScript consumer installs the packed npm archive into a temporary
workspace, compiles with strict type checking, and runs API checks against
the installed package.

Frozen parity fixtures are shared by the core tests, Web tests and TypeScript
consumer. They cover complete matrices, function and locator markers, and
encoding/decoding metadata.

Regenerate fixtures with `node scripts/update-qr-parity-fixtures.mjs` only
when intentionally updating the recorded encoding contract. Build the Web
package first and review the generated changes. Normal tests and CI do not
regenerate fixtures.

iOS rendering and Swift interoperability require macOS and Xcode. Run the
repository's macOS verification job in addition to the checks above.

On macOS with Xcode and an installed iOS simulator, verify the native API with:

```bash
# Use iosX64Test on an Intel Mac.
./gradlew --no-configuration-cache :dalma-qr-core:iosSimulatorArm64Test
./gradlew --no-configuration-cache :dalma-qr-core:assembleDalmaQRReleaseXCFramework
bash scripts/verify-ios-swift-api.sh
bash scripts/test-ios-swift-api.sh
```

The Swift test script copies the built XCFramework into the local test package
under `tests/ios-swift` and runs XCTest on an available iPhone simulator.
This package is test infrastructure, not a published Swift Package dependency.

The QR encoder, QR matrix decoder, SVG renderer, Android View, and UIKit renderer have no
third-party QR-generation or QR-decoding dependency. Gradle and the Kotlin
Multiplatform/Android plugins are build tools; the optional `dalma-qr-compose` module adds AndroidX
Compose UI solely to expose a Compose API.

## Release a new version

1. Set `VERSION_NAME` in `gradle.properties`.
2. Run `./gradlew updateVersionedDocs` to regenerate `README.md`
   and `DalmaQR.podspec`.
3. Update `CHANGELOG.md` and review the versioned release notes. Remove the unreleased label
   and review preview wording before tagging. Include the source changes, templates,
   and generated documentation in a pull request.
4. Merge after the `Verify` workflow succeeds, then wait for verification
   of the resulting `main` commit.
5. Create and push a matching tag, such as the current `VERSION_NAME`,
   from that verified commit. The tag must not have a `v` prefix.

The GitHub Release uses `docs/releases/<version>.md` when present. Otherwise GitHub generates
the notes. Use absolute URLs in the notes so links work on the release page.

Pushing the tag starts `.github/workflows/release.yml`:

- `native-ios` builds the XCFramework, checks the Swift API, runs Swift XCTest, and creates
  the GitHub Release. A separate read-only job, `validate-ios`, runs CocoaPods
  lint against the published archive.
- After `validate-ios` succeeds, `npm-web` tests and packages the Web adapter
  and publishes `dalma-qr` to npm only when the repository variable
  `NPM_AUTO_PUBLISH` is set to `true`. Otherwise the tag run skips this job.
- After `validate-ios` succeeds, `maven-central` uploads signed Kotlin Multiplatform
  and Android publications to the Central Portal. Review the deployment and
  select **Publish** after validation.

### Maven Central release checklist

- Verify ownership of `io.github.eugeneponomarev` in the Central Portal.
  Set `MAVEN_CENTRAL_USERNAME` and `MAVEN_CENTRAL_PASSWORD` to a Portal token pair.
- Publish the public PGP key. Configure the armored private signing key as
  `GPG_KEY_CONTENTS` and its passphrase as `SIGNING_PASSWORD` in Actions secrets.
  Set `SIGNING_KEY_ID` when selecting a signing subkey.
- Wait for the unsigned macOS Maven Local check in Verify. It checks the root
  metadata, target artifacts, POMs and internal dependency coordinates.
  For each Android AAR it also checks for nonempty sources and Javadoc JARs.
  The same job runs `verifyConsumers` from `tests/maven-consumer` against that
  repository. It assembles Android View and Compose debug APKs, runs JVM
  round trips and parses SVG output. It also checks all three dependency graphs.
  It does not exercise the real token, signing key or Portal validation.
- Use a new version for each release. Once it is published, test
  `io.github.eugeneponomarev:dalma-qr-core:<version>`, `dalma-qr-android-view`
  and `dalma-qr-compose` in an external app with `google()` and `mavenCentral()`.
  Update the installation guide and README template after confirming availability.
### Retry one release channel

Before retrying, check the existing deployment in Central Portal or the package
version on npm. If Central already validated the deployment, review it there.
Do not upload a duplicate or recreate the tag.

1. In GitHub Actions, select **Create release** and **Run workflow** on `main`.
2. Enter the existing tag without a `v` prefix. Start with `validate-only`.
   This checks the tag, its ancestry in main and its own `VERSION_NAME`.
   It does not build artifacts, test credentials or contact Central.
3. Check the logged commit against the original release. Run again with the same
   tag and choose exactly one channel:
   - `validate-ios` repeats CocoaPods lint only. It never creates a release.
   - `maven-central` signs and uploads to Central Portal for manual review.
   - `npm-web` publishes the web package directly to npm.

If lint fails after release creation, fix any transient issue and re-run failed
jobs on the original tag run. Do not re-run all jobs. If release creation itself
failed, check for a partial release and missing assets before retrying.
Manual runs skip framework builds and release creation. Manual lint does not
trigger uploads. Verify lint succeeded before retrying either upload manually.
Tag pushes require successful lint for Central and for opt-in npm publication.
Runs for the same tag are serialized. A new run
rebuilds the tagged sources, so fixes to library code require a new tag.

### Verify each release channel

1. Check the GitHub Release for the XCFramework ZIP and its SHA-256 file.
   Verify the checksum and confirm the published podspec passed lint.
2. Confirm the npm publication (manual or automated) and run
   `npm view dalma-qr@<version> version` with the release version.
3. Request the new tag on JitPack and check its build log.
4. After publishing in Central Portal, check the actual repository before
   updating the README. For example, replace both version placeholders in
   `https://repo1.maven.org/maven2/io/github/eugeneponomarev/dalma-qr-core/<version>/dalma-qr-core-<version>.pom`.
   Allow time for replication and verify all three modules in a clean project.
5. Once dependency resolution succeeds, update the README template, regenerate
   the README, add the Central badge, and update installation, positioning and
   comparison pages together.

### Other channels

For the first release, leave `NPM_AUTO_PUBLISH` unset. From a clean checkout
of the verified tag, build the npm archive, run the packed TypeScript consumer
and publish that exact tested archive once using an authorized npm account
with two-factor authentication. Verify the package and version in the registry
before enabling automation. Never retry a version already published.

Both manual `npm-web` dispatch and automatic npm publication require a
Trusted Publisher configured for
`EugenePonomarev/dalma-qr`, workflow `release.yml`,
with direct `npm publish` allowed. Set `NPM_AUTO_PUBLISH=true` for subsequent
tags once trust is configured. Manual dispatch bypasses the variable.

JitPack builds the Android/JVM artifacts from the same public tag
when that version is first requested.
