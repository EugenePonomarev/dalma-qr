<!-- Generated from docs/templates/README.md.template. Change VERSION_NAME only in gradle.properties. -->

<a href="https://eugeneponomarev.github.io/dalma-qr/"><img src="docs/assets/hero.png" width="100%" alt="Dalma QR — Every spot in its place. Android, iOS and Web. Scan to explore the gallery and builder."></a>

Create distinctive, scannable QR codes for Android, iOS and Web.
Try a theme, add your logo and check contrast before exporting a PNG or SVG.

[Open the QR Builder](https://eugeneponomarev.github.io/dalma-qr/playground.html) · [Explore the gallery](https://eugeneponomarev.github.io/dalma-qr/gallery.html) · [Installation](docs/installation.md) · [Migration guide](docs/migration.md)

<p align="center">
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/github/license/EugenePonomarev/dalma-qr"></a>
  <a href="https://github.com/EugenePonomarev/dalma-qr/releases"><img alt="Release tag" src="https://img.shields.io/github/v/tag/EugenePonomarev/dalma-qr?label=release"></a>
  <a href="https://jitpack.io/#EugenePonomarev/dalma-qr"><img alt="JitPack" src="https://jitpack.io/v/EugenePonomarev/dalma-qr.svg"></a>
  <a href="https://www.npmjs.com/package/dalma-qr"><img alt="npm" src="https://img.shields.io/npm/v/dalma-qr"></a>
  <a href="https://github.com/EugenePonomarev/dalma-qr/actions/workflows/verify.yml"><img alt="Verify" src="https://github.com/EugenePonomarev/dalma-qr/actions/workflows/verify.yml/badge.svg"></a>
</p>

> **0.6.0** — These examples use the Dalma QR package names. Check availability for your platform before installing. For earlier versions, use the README at the corresponding Git tag.

## Generate an SVG in Kotlin

```kotlin
import io.github.eugeneponomarev.dalmaqr.core.QrCodeGenerator
import io.github.eugeneponomarev.dalmaqr.render.SvgQrRenderer
import io.github.eugeneponomarev.dalmaqr.theme.QrThemes

val qrCode = QrCodeGenerator.encodeText("https://eugeneponomarev.github.io/dalma-qr/")
val style = QrThemes.Fintech.createStyle()
val svg = SvgQrRenderer.render(qrCode, style)
```

## Why Dalma QR

1. **Safety contract + scanability report.** Gradient colours are validated across every
   reachable interpolation colour (opaque, dark-on-light, at least `4.5:1` contrast). Logo
   placement is aligned to whole modules, kept away from mandatory QR patterns and checked
   against the Reed–Solomon budget of every affected block. `analyzeScanability` reports
   errors, warnings and measurements before you render. → [Scanability](docs/scanability.md)
2. **Works without Google Play services.** Encoding and rendering run locally on supported Android
   devices, including devices without Google Play services. No ZXing runtime, no GMS.
   → [Positioning](docs/positioning.md)
3. **One engine, three platforms.** Android, iOS and Web share the encoder, themes, style
   validation and frozen parity fixtures. Same payload and settings give equivalent output.
   UI adapters are native per platform; the Compose adapter is Android-only.
   → [Parity contract](docs/parity.md)

For a shared Compose UI or barcode scanning from images, see the [library comparison](docs/comparison.md).

## Install

### Android and JVM

Check [Maven Central](https://central.sonatype.com/artifact/io.github.eugeneponomarev/dalma-qr-core/0.6.0) for this version. Add `google()` and `mavenCentral()` to your dependency repositories. Choose one module.

```kotlin
dependencies {
    implementation("io.github.eugeneponomarev:dalma-qr-compose:0.6.0")
    // For Android Views without Compose, use this instead.
    // implementation("io.github.eugeneponomarev:dalma-qr-android-view:0.6.0")
    // For JVM or Android without a UI adapter, use core alone.
    // implementation("io.github.eugeneponomarev:dalma-qr-core:0.6.0")
}
```

### iOS

Download `DalmaQR.xcframework.zip` from the [release](https://github.com/EugenePonomarev/dalma-qr/releases/tag/0.6.0), extract it, add `DalmaQR.xcframework` to your target and use `import DalmaQR`. See [CocoaPods setup](docs/installation.md#native-ios).

### Web

Check [npm](https://www.npmjs.com/package/dalma-qr/v/0.6.0) for this version, then run `npm install dalma-qr@0.6.0`. See [JavaScript and TypeScript examples](docs/web.md).

## Platforms

| Platform | Module / API | Use it in |
| --- | --- | --- |
| Android Views | `dalma-qr-android-view` / `StyledQrView` | Kotlin/Java code and XML layouts |
| Android Compose | `dalma-qr-compose` / `StyledQrCode` | Jetpack Compose |
| iOS UIKit | `dalma-qr-core` / `StyledQrImageRenderer` | UIKit code |
| iOS SwiftUI | `examples/ios/StyledQrCodeView.swift` | `UIViewRepresentable` adapter in the app target |
| Web / JavaScript | `dalma-qr-web` / `renderStyledQrSvg` | Browser applications bundled as ES modules |

The Compose adapter is Android-only. Encoding, matrix decoding and SVG generation also run
on the JVM and in Node.js.

## Safety contract

- Gradient colours and explicitly customised finder colours must be opaque, darker than an
  opaque background and have at least `4.5:1` contrast. Validation covers every reachable
  colour in the shared 8-bit interpolation model.
- Logo placement is aligned to whole modules and rejected when it overlaps mandatory QR
  patterns or exceeds the permitted Reed–Solomon correction budget in any affected block.
- Ordinary solid foreground colours are not universally rejected for low contrast.
- These checks do not guarantee optical readability in every environment; test final images
  on your target devices.

Seven themes (Aurora, Fintech, Minimal, Neon, Wedding, Coffee, Cyber), custom module shapes,
linear gradients and independent finder layers are shared by all platforms:
[docs/styling.md](docs/styling.md).

## Scanability report

`analyzeScanability` (Kotlin), `StyledQrScanabilityAnalyzer` (Swift) and
`analyzeStyledQrScanability` (Web) analyze an encoded matrix and a valid style before
rendering: configuration errors, warnings, pixels-per-module, contrast and Reed–Solomon
headroom for the logo. → [docs/scanability.md](docs/scanability.md)

## Documentation

| Topic | Document |
| --- | --- |
| Design goals and limitations | [docs/positioning.md](docs/positioning.md) |
| Comparison with QRose, qrcode-kotlin, ZXing | [docs/comparison.md](docs/comparison.md) |
| Gallery | [docs/gallery.md](docs/gallery.md) |
| Installation, iOS distribution, quick start, decoding | [docs/installation.md](docs/installation.md) |
| Android View, XML and Compose | [docs/android.md](docs/android.md) |
| iOS UIKit, SwiftUI and safe Swift configuration | [docs/ios.md](docs/ios.md) |
| Web / npm / TypeScript API | [docs/web.md](docs/web.md) |
| Themes and safe linear gradients | [docs/styling.md](docs/styling.md) |
| Scanability report and logo safety rules | [docs/scanability.md](docs/scanability.md) |
| Cross-platform parity and output geometry | [docs/parity.md](docs/parity.md) |
| Build, tests, fixtures and release process | [docs/development.md](docs/development.md) |
| Hero / social preview assets | [docs/assets/README.md](docs/assets/README.md) |

Live tools: [QR Builder](https://eugeneponomarev.github.io/dalma-qr/playground.html) ·
[documentation site](https://eugeneponomarev.github.io/dalma-qr/).

## Build

JDK 17 and the included Gradle wrapper. The README is generated: edit
`docs/templates/README.md.template`, then run `./gradlew updateVersionedDocs` and
`./gradlew checkVersionedDocs`. Full build, test and release instructions:
[docs/development.md](docs/development.md).

## License

[MIT](LICENSE).
