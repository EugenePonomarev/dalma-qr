import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("../../", import.meta.url));
const logo = readFileSync(new URL("../site/brand/logo-light.png", import.meta.url)).toString("base64");
const qr = readFileSync(new URL("../gallery/linear-gradient.svg", import.meta.url), "utf8")
  .replace(/^<svg[^>]+>/, "").replace(/<\/svg>\s*$/, "");

for (const [name, height, scale] of [["hero", 460, 8], ["social-preview", 640, 10]]) {
  const cy = height / 2;
  const size = 45 * scale;
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1280" height="${height}">
  <rect width="1280" height="${height}" fill="#f7f6f2"/>
  <rect x="738" width="542" height="${height}" fill="#ded8ff"/>
  <g transform="translate(0 ${cy})" font-family="Inter" fill="#16151b">
    <image xlink:href="data:image/png;base64,${logo}" x="65" y="-152" width="139" height="144"/>
    <text x="221" y="-40" font-size="92" font-weight="800" letter-spacing="-5">Dalma QR</text>
    <text x="72" y="53" font-size="49" font-weight="600" letter-spacing="-2">Every spot in its place.</text>
    <text x="75" y="123" font-size="26" font-weight="500" fill="#5641ae">Android   ·   iOS   ·   Web</text>
    <rect x="705" y="-130" width="65" height="65" rx="16" fill="#16151b"/>
    <rect x="668" y="-44" width="32" height="32" rx="8" fill="#7857ef"/>
    <rect x="747" y="6" width="22" height="22" rx="6" fill="#fff"/>
    <rect x="${1010-size/2-4}" y="${-size/2-4}" width="${size+8}" height="${size+8}" rx="12" fill="#fff"/>
    <g transform="translate(${1010-size/2} ${-size/2}) scale(${scale})">${qr}</g>
  </g></svg>`;
  execFileSync("inkscape", ["--pipe", "--export-type=png", "--export-filename=docs/assets/"+name+".png"], {cwd:root,input:svg});
}
