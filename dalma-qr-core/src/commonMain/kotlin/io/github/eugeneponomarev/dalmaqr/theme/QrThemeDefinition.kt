package io.github.eugeneponomarev.dalmaqr.theme

import io.github.eugeneponomarev.dalmaqr.render.QrColor
import io.github.eugeneponomarev.dalmaqr.render.QrFinderPatternShape
import io.github.eugeneponomarev.dalmaqr.render.QrFunctionPatternStyle
import io.github.eugeneponomarev.dalmaqr.render.QrModuleShape

internal data class QrThemeDefinition(
    val foreground: QrColor,
    val background: QrColor,
    val moduleShape: QrModuleShape,
    val moduleScalePermille: Int,
    val functionPatternStyle: QrFunctionPatternStyle,
    val finderPatternShape: QrFinderPatternShape,
    val logoDefaults: QrThemeLogoDefaults,
)

internal data class QrThemeLogoDefaults(
    val sizePermille: Int,
    val paddingPermille: Int,
    val background: QrColor,
)