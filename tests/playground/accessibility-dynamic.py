"""Independent interactive Builder accessibility scenarios (S11.5A)."""
import base64
import json
import threading
from functools import partial
from http.server import ThreadingHTTPServer

from playwright.sync_api import sync_playwright, expect
import importlib.util
from pathlib import Path

_baseline_path = Path(__file__).resolve().with_name(
    "accessibility-baseline.py"
)
_spec = importlib.util.spec_from_file_location(
    "accessibility_baseline", _baseline_path
)
_baseline = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_baseline)

AXE = _baseline.AXE
SITE = _baseline.SITE
ROOT = _baseline.ROOT
Handler = _baseline.Handler

REPORT = ROOT / "build/accessibility-dynamic/report.json"


def preview(page):
    expect(page.locator("#preview")).to_be_visible()
    page.wait_for_function("""() => {
      const img = document.querySelector('#preview');
      return img.complete && img.naturalWidth > 0;
    }""")
    expect(page.locator("#copy-code")).to_be_enabled()
    expect(page.locator("#generated-code")).not_to_have_text("")


def activate(page, selector, key="Enter"):
    control = page.locator(selector)
    control.focus()
    expect(control).to_be_focused()
    page.keyboard.press(key)
    expect(control).to_be_focused()
    return control


def changed(page, before):
    page.wait_for_function(
        "before => document.querySelector('#preview').getAttribute('src') !== before",
        arg=before)
    preview(page)


def scenario(page, name):
    before = page.locator("#preview").get_attribute("src")
    if name == "A01":
        expect(page.locator('#presets button[value="fintech"]')).to_have_attribute("aria-pressed", "true")
    elif name == "A02":
        activate(page, "#settings-panel > summary")
        expect(page.locator("#settings-panel")).to_have_attribute("open", "")
        expect(page.locator("#theme-name")).to_be_visible()
    elif name == "A03":
        activate(page, '#presets button[value="minimal"]')
        expect(page.locator('#presets button[value="minimal"]')).to_have_attribute("aria-pressed", "true")
        expect(page.locator("#theme")).to_have_value("minimal")
        changed(page, before)
    elif name == "A04":
        radio = activate(page, '#shape input[value="diamond"]', "Space")
        expect(radio).to_be_checked()
        expect(page.locator("#diamond-tip")).to_be_visible()
        changed(page, before)
    elif name == "A05":
        expect(activate(page, "#linear-mode", "Space")).to_be_checked()
        expect(page.locator("#gradient-options")).to_be_visible()
        activate(page, '#gradient-presets button[aria-label="Lagoon"]')
        expect(page.locator('#gradient-presets button[aria-label="Lagoon"]')).to_have_attribute("aria-pressed", "true")
        activate(page, '#directions button[aria-label="Left to right"]')
        expect(page.locator("#direction-label")).to_have_text("Left to right")
        expect(page.locator("#gradient-start-hex")).to_have_value("#142080")
        changed(page, before)
    elif name in ("A06", "A07"):
        with page.expect_file_chooser() as chooser:
            activate(page, "#logo-choose")
        image = page.evaluate("""() => {
            const canvas = document.createElement("canvas");
            canvas.width = canvas.height = 32;
            canvas.getContext("2d").fillRect(4, 4, 24, 24);
            return canvas.toDataURL().split(",")[1];
        }""")
        chooser.value.set_files(dict(name="logo.png", mimeType="image/png",
                                     buffer=base64.b64decode(image)))
        expect(page.locator("#logo-name")).to_have_text("logo.png")
        expect(page.locator("#logo-settings")).to_be_visible()
        expect(page.locator("#logo-choose")).to_have_accessible_name("Replace image")
        expect(page.locator("#logo-remove")).to_be_visible()
        expect(page.locator("#logo-budget")).to_be_visible()
        changed(page, before)
        if name == "A07":
            uploaded = page.locator("#preview").get_attribute("src")
            expect(activate(page, "#logo-size", "ArrowLeft")).to_have_value("15")
            expect(page.locator("#logo-size-label")).to_have_text("15%")
            expect(activate(page, "#logo-padding", "ArrowLeft")).to_have_value("1")
            expect(page.locator("#logo-padding-label")).to_have_text("1%")
            circle = activate(page, '#logo-shapes button[value="circle"]')
            expect(circle).to_have_attribute("aria-pressed", "true")
            expect(page.locator("#logo-radius-row")).to_be_hidden()
            changed(page, uploaded)
    elif name in ("A08", "A09", "A10"):
        content = page.locator("#content")
        status = page.locator("#status")
        content.fill("" if name == "A08" else "x" * 4096)
        expect(content).to_be_focused()
        expect(status).to_have_attribute("role", "status")
        expect(status).to_have_attribute("aria-live", "polite")
        expect(status).to_be_visible()
        if name == "A08":
            expect(status).to_have_text("Enter content to generate a QR code.")
        else:
            expect(status).to_contain_text("Payload is too long")
            expect(page.locator("#status.error")).to_be_visible()
        expect(page.locator("#preview")).to_be_hidden()
        expect(page.locator("#preview[src]")).to_have_count(0)
        expect(page.locator("#generated-code")).to_have_text("")
        expect(page.locator("#download button:enabled")).to_have_count(0)
        for selector in ("#download button:first-of-type", "#expand-qr", "#copy-code"):
            expect(page.locator(selector)).to_be_disabled()
        if name != "A10":
            return
        recovered = "https://example.org/recovered"
        content.fill(recovered)
        changed(page, before)
        expect(content).to_be_focused()
        expect(status).to_have_text("")
        expect(page.locator("#status.error")).to_have_count(0)
        expect(page.locator("#generated-code")).to_contain_text(recovered)
        expect(page.locator("#download button:enabled")).to_have_count(5)
        expect(page.locator("#expand-qr")).to_be_enabled()
    elif name == "A11":
        warning = page.locator("#zone-warning")
        expect(warning).to_be_hidden()
        expect(activate(page, '#zone input[value="0"]', "Space")).to_be_checked()
        expect(warning).to_be_visible()
        expect(warning).to_have_attribute("role", "status")
        expect(warning).to_contain_text("4 modules")
        changed(page, before)
        activate(page, "#checks > summary")
        expect(page.locator("#measurements")).to_be_visible()
    else:
        raise ValueError(name)
    preview(page)


def audit(page, url, row):
    errors = row["errors"]
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    page.set_default_timeout(12000)
    page.goto(url, wait_until="networkidle")
    page.wait_for_function("theme => document.documentElement.dataset.appearance === theme",
                           arg=row["theme"])
    preview(page)
    page.evaluate("document.fonts.ready.then(() => true)")
    scenario(page, row["case"])
    row["focus"] = page.evaluate("() => ({tag:document.activeElement.tagName, id:document.activeElement.id})")
    page.add_script_tag(path=str(AXE))
    row.update(page.evaluate("""async () => {
      const { violations, incomplete, passes, testEngine } = await axe.run(document, {
        runOnly: {type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}
      });
      return { violations, incomplete, passedRules: passes.length, axe: testEngine.version };
    }"""))


def main():
    if not AXE.is_file() or not (SITE / "playground.html").is_file():
        raise SystemExit("Build docs-site and install axe-core in build/a11y first")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(SITE))) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                for width in (390, 1440):
                    for theme in ("light", "dark"):
                        for name in ("A01", "A02", "A03", "A04", "A05", "A06", "A07", "A08", "A09", "A10", "A11"):
                            row = dict(case=name, width=width, theme=theme, errors=[], browser=browser.version)
                            rows.append(row)
                            page = browser.new_page(viewport={"width": width, "height": 900}, color_scheme=theme)
                            url = f"http://127.0.0.1:{server.server_port}/playground.html#theme=fintech"
                            try:
                                audit(page, url, row)
                            except Exception as exc:
                                row["errors"].append(str(exc))
                            finally:
                                try:
                                    name = f"{row['case']}-{width}-{theme}.png"
                                    page.screenshot(path=str(REPORT.parent / name), timeout=5000)
                                    row["screenshot"] = name
                                except Exception as exc:
                                    row["errors"].append(f"Screenshot: {exc}")
                                page.close()
                            print(row["case"], width, theme, "violations:",
                                  [v["id"] for v in row.get("violations", [])],
                                  "errors:", row["errors"], flush=True)
                            REPORT.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
                browser.close()
        finally:
            server.shutdown()
    print("Cases:", len(rows), "with violations:", sum(bool(r.get("violations")) for r in rows),
          "with errors:", sum(bool(r["errors"]) for r in rows))
    print("Report:", REPORT)
    if any(r["errors"] for r in rows):
        raise SystemExit(2)
    if any(r["violations"] for r in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
