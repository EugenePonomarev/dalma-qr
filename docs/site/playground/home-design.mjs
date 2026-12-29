import { createConfig } from "./config.mjs";

export function presetState(d, fg) {
  return {
    values: { theme: "fintech", "finder-outer-color": fg, "finder-center-color": fg },
    checked: { "finder-outer-custom": false, "finder-center-custom": false, "solid-mode": true, "linear-mode": false },
    selected: { shape: d.shape, "finder-outer": d.frame, "finder-center": d.center, ecc: "H",
      zone: "4", patterns: d.patterns, surface: "lavender", output: "" },
    modules: { scale: Number(d.scale), radius: Number(d.radius), custom: 4 },
    colors: { fg, bg: null, opacity: null },
    gradient: { colors: ["#075985", "#6d28d9"], coords: [0, 0, 100, 100] },
    logo: { asset: { demo: true }, shape: d.backing, backgroundHex: null,
      size: "16", padding: "2", radius: "18", opacity: "100" },
  };
}

export function setGradient(state, enabled) {
  state.checked["solid-mode"] = !enabled;
  state.checked["linear-mode"] = enabled;
}

// Keep the style link in Builder units. Convert once for the renderer, checks and code examples.
export function homeConfig(state, content, logoUri) {
  const { selected, logo, modules, colors, gradient } = state;
  const [outer, center] = [selected["finder-outer"], selected["finder-center"]];
  const rounded = [selected.shape, outer, center].includes("rounded-square");
  const [startX, startY, endX, endY] = gradient.coords.map(value => value / 100);
  return createConfig({
    content, themeId: state.values.theme, errorCorrection: selected.ecc,
    shape: selected.shape, moduleScale: modules.scale / 100,
    roundedModuleRadiusFraction: rounded ? modules.radius / 100 : null,
    finderOuterShape: outer, finderCenterShape: center,
    functionPatternStyle: selected.patterns, quietZoneModules: Number(selected.zone),
    colors: { foreground: colors.fg },
    gradient: state.checked["linear-mode"] ? {
      startColor: gradient.colors[0], endColor: gradient.colors[1], startX, startY, endX, endY,
    } : null,
    logo: logo.asset ? {
      dataUri: logoUri, backgroundShape: logo.shape,
      backgroundAlpha: Math.round(Number(logo.opacity) * 255 / 100),
      sizeFraction: Number(logo.size) / 100, paddingFraction: Number(logo.padding) / 100,
      cornerRadiusFraction: Number(logo.radius) / 100,
    } : null,
  });
}
