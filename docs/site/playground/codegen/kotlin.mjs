import { kotlinString } from "./escaping.mjs";
import { finderImports, kotlinStyle } from "./kotlin-style.mjs";

export function makeAndroidCode(config) {
  const styleName = config.logo ? "makeLogoQrStyle" : "makeQrStyle";
  return [
    "import io.github.eugeneponomarev.dalmaqr.core.QrCodeGenerator",
    "import io.github.eugeneponomarev.dalmaqr.core.QrErrorCorrectionLevel",
    ...finderImports(config),
    ...(config.galleryRaster ? ["import io.github.eugeneponomarev.dalmaqr.render.QrRasterRenderOptions", "import io.github.eugeneponomarev.dalmaqr.render.QrRasterSizeMode"] : []),
    ...(config.modules.functionPatternStyle === null ? [] : [
      "import io.github.eugeneponomarev.dalmaqr.render.QrFunctionPatternStyle",
    ]),
    "import io.github.eugeneponomarev.dalmaqr.render.QrModuleShape",
    "import io.github.eugeneponomarev.dalmaqr.render.QrStyle",
    "import io.github.eugeneponomarev.dalmaqr.render.QrStyleConfiguration",
    "import io.github.eugeneponomarev.dalmaqr.render.SvgQrRenderer",
    "import io.github.eugeneponomarev.dalmaqr.theme.QrThemes",
    "",
    `private fun ${styleName}(): QrStyle {`,
    ...kotlinStyle(config, "    "),
    "    return style",
    "}",
    "",
    config.logo ? "fun renderWithLogo(logoDataUri: String): String? {" : "fun renderQr(): String? {",
    `    val content = ${kotlinString(config.content)}`,
    "    if (content.isBlank()) return null",
    `    val style = ${styleName}()`,
    "    val qrCode = QrCodeGenerator.encodeText(",
    "        text = content,",
    `        errorCorrection = QrErrorCorrectionLevel.${config.errorCorrection},`,
    ...(config.minVersion !== 1 ? [`        minVersion = ${config.minVersion},`] : []),
    ...(config.maxVersion !== 40 ? [`        maxVersion = ${config.maxVersion},`] : []),
    "    )",
    config.galleryRaster ? `    return SvgQrRenderer.renderWithRasterOptions(qrCode, QrRasterRenderOptions(sizePx = ${config.galleryRaster.sizePx}, sizeMode = QrRasterSizeMode.${config.galleryRaster.sizeMode}), style${config.logo ? ", logoDataUri = logoDataUri" : ""})` : config.logo
      ? "    return SvgQrRenderer.render(qrCode, style, logoDataUri = logoDataUri)"
      : "    return SvgQrRenderer.render(qrCode, style)",
    "}",
  ].join("\n");
}
