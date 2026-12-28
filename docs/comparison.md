# Choosing a QR library

Start with the input you have and the output your application needs. The links below point to each project's own documentation, reviewed on 2026-12-28. These are examples of supported workflows. The table does not rank performance or imply that a feature is exclusive to one library.

| Your task | Project to evaluate | What to try |
| --- | --- | --- |
| Keep a branded QR design consistent across Android, iOS and Web | [Dalma QR](../README.md) | Start with one theme, check logo placement and compare the same payload across platforms. |
| Draw barcodes directly in a shared Compose Multiplatform UI | [QRose](https://github.com/alexzhirkevich/qrose) | Try its Compose painters for QR, Data Matrix or Aztec. |
| Generate a QR image with a Kotlin builder | [qrcode-kotlin](https://github.com/g0dkar/qrcode-kotlin) | Compare square, circular and rounded modules using the builder examples. |
| Read QR and other barcode formats from images in Java | [ZXing](https://github.com/zxing/zxing) | Evaluate the core image decoder. The project describes its maintenance policy in the README. |

## Where Dalma QR fits

The [Android adapter](android.md) supports XML, Views and Jetpack Compose on Android. On iOS the [UIKit renderer](ios.md) can be wrapped in SwiftUI. The [Web module](web.md) exports SVG and PNG. See [parity](parity.md) for the properties that shared tests compare.

The [scanability report](scanability.md) helps identify contrast and logo risks before export. Test the final artwork at its intended size and on the target devices. The report cannot predict every camera, display or print condition.

If you already have a sampled matrix, the [matrix decoder](installation.md#decode-a-qr-matrix) can read supported payloads. For a photograph or camera frame, use a detector or an image scanner first.
