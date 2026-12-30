# Android: View, XML and Compose

> Part of the [Dalma QR documentation](../README.md). Related: [Installation](installation.md) · [Parity](parity.md).

Follow the [Maven Central setup](installation.md#maven-central) and replace `<version>` with the Dalma QR version you use, for example `0.6.0`.

## Requirements

Android API 26 (Android 8.0) or newer. The Android artifacts target Java 17 bytecode. See the [reference build configuration](installation.md#reference-build-configuration) for Kotlin, AGP, compileSdk and Compose versions.

## Android View and XML

Add the Android View module, then create `StyledQrView` exactly as any other Android view:

```kotlin
dependencies {
    implementation("io.github.eugeneponomarev:dalma-qr-android-view:<version>")
}
```

In your Android source file

```kotlin
val qrView = StyledQrView(context).apply {
    setQrCode(
        content = "https://eugeneponomarev.github.io/dalma-qr/",
        errorCorrection = QrErrorCorrectionLevel.H,
        style = QrStyle(
            foreground = QrColor.fromHex("#14532D"),
            moduleShape = QrModuleShape.Circle,
            moduleScale = 0.92,
            functionPatternStyle = QrFunctionPatternStyle.MatchDataModules,
        ),
    )
}
```

The same component supports XML. Its `qrLogo` attribute accepts a bitmap, vector, or other Android
drawable resource. Its logo area is still validated by the shared renderer.

```xml
<io.github.eugeneponomarev.dalmaqr.android.StyledQrView
    xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="240dp"
    android:layout_height="240dp"
    app:qrContent="https://eugeneponomarev.github.io/dalma-qr/"
    app:qrErrorCorrection="h"
    app:qrForegroundColor="#14532D"
    app:qrModuleShape="circle"
    app:qrModuleScale="0.92"
    app:qrFunctionPatternStyle="matchDataModules" />
```

A safe foreground gradient can also be configured directly from XML:

```xml
<io.github.eugeneponomarev.dalmaqr.android.StyledQrView
    xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="240dp"
    android:layout_height="240dp"
    app:qrContent="https://eugeneponomarev.github.io/dalma-qr/"
    app:qrGradientStartColor="#075985"
    app:qrGradientEndColor="#6D28D9"
    app:qrGradientStartX="0.0"
    app:qrGradientStartY="0.0"
    app:qrGradientEndX="1.0"
    app:qrGradientEndY="1.0" />
```

Both gradient colours must be provided together. The coordinate attributes are
optional and default to the full diagonal from `(0, 0)` to `(1, 1)`.
The same safety validation as the shared `QrStyle` API applies during inflation.

This example shows a subset of the supported XML attributes.
See `dalma-qr-android-view/src/main/res/values/attrs.xml` for the complete list.

`app:qrFunctionPatternStyle` is optional. When omitted, it defaults to `matchDataModules`,
matching the shared `QrStyle` default. Explicit `preserveAll` and
`preserveFindersAndAlignment` values keep their existing meanings.

`QrStyle` validates its configuration eagerly. Invalid gradient coordinates,
alpha values, or contrast throw `IllegalArgumentException` when the style is
constructed. These construction-time errors occur before rendering and therefore
are not reported through renderer properties such as `StyledQrView.lastRenderError`.

## Jetpack Compose

`dalma-qr-compose` is optional: it is the only module that brings an AndroidX Compose UI dependency.
It delegates to `StyledQrView`, so styling and logo-safety rules stay identical to XML and
imperative code.

```kotlin
dependencies {
    implementation("io.github.eugeneponomarev:dalma-qr-compose:<version>")
}
```

In your Android source file

```kotlin
StyledQrCode(
    content = "https://eugeneponomarev.github.io/dalma-qr/",
    modifier = Modifier.size(240.dp),
    style = QrStyle(
        foreground = QrColor.fromHex("#143A5A"),
        moduleShape = QrModuleShape.RoundedSquare,
        moduleScale = 0.92,
    ),
)
```

## Android XML logo backing

The XML adapter also supports an independent logo background, shape and radius:

```xml
<io.github.eugeneponomarev.dalmaqr.android.StyledQrView
    xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="240dp"
    android:layout_height="240dp"
    app:qrContent="https://eugeneponomarev.github.io/dalma-qr/"
    app:qrErrorCorrection="h"
    app:qrBackgroundColor="#FFF0CC"
    app:qrLogo="@drawable/logo"
    app:qrLogoSizeFraction="0.18"
    app:qrLogoPaddingFraction="0.04"
    app:qrLogoBackgroundColor="#DDEEFF"
    app:qrLogoBackgroundShape="roundedSquare"
    app:qrLogoCornerRadiusFraction="0.22" />
```

Background shapes are `square`, `roundedSquare` and `circle`.
Android XML colour literals use Android's colour syntax, including
`#AARRGGBB` when alpha is supplied.
