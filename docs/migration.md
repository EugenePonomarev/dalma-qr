# Migrating to Dalma QR 0.6.0

This preview covers the move from Styled QR KMP. Upgrade when the artifacts for your platform are available. The Kotlin package and iOS module changes require rebuilding consumers.

## Android and JVM

Use [one distribution channel](installation.md#android-and-jvm) for every direct dependency. For Maven Central the group is `io.github.eugeneponomarev`. Do not keep the previous JitPack dependency alongside its replacement.

| Previous artifact | New artifact |
| --- | --- |
| `qrcode-core` | `dalma-qr-core` |
| `qrcode-android-view` | `dalma-qr-android-view` |
| `qrcode-compose` | `dalma-qr-compose` |

Replace the package prefix `io.github.eugeneponomarev.styledqr` with `io.github.eugeneponomarev.dalmaqr` in imports, fully qualified references and Android layouts. For example, the XML view is now `io.github.eugeneponomarev.dalmaqr.android.StyledQrView`. Update both opening and closing tags.

## iOS

Remove the previous `StyledQrKmp` framework or pod. Add the [DalmaQR framework or standalone podspec](installation.md#native-ios) and replace `import StyledQrKmp` with `import DalmaQR`. Keep class names such as `StyledQrImageRenderer`.

## Web

Replace `styled-qr-kmp-web` with `dalma-qr` in your dependencies and imports. Refresh your lockfile. Existing named exports keep their names. See [Web examples](web.md).

## Links and existing QR codes

Update bookmarks and deep links to [the new site](https://eugeneponomarev.github.io/dalma-qr/). Replace `/styled-qr-kmp/` with `/dalma-qr/` and preserve the page, query and fragment. Previously exported QR images still contain their original text. Regenerate any that should open the new site and verify the decoded URL before printing.
