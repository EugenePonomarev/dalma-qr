"""Local Chromium measurements. Run after buildDocsSite. No network throttling."""
import argparse
import gzip
import json
import platform
import statistics
import subprocess
import threading
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "build/docs-site"
OUT = ROOT / "build/performance-baseline/report.json"
PAGES = ("index", "gallery", "getting-started", "safety", "playground")


class Handler(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".mjs": "text/javascript"}

    def log_message(self, *args):
        pass


def inventory():
    files = []
    for path in SITE.rglob("*"):
        if path.is_file():
            data = path.read_bytes()
            files.append(dict(path=path.relative_to(SITE).as_posix(), bytes=len(data),
                              gzipEstimate=len(gzip.compress(data, compresslevel=6, mtime=0))))
    return sorted(files, key=lambda f: -f["bytes"])


INIT = """
performance.setResourceTimingBufferSize(3000);
window.bench = {longTasks: []};
new PerformanceObserver(list => {
    for (const entry of list.getEntries()) bench.longTasks.push(entry.duration);
}).observe({type: 'longtask', buffered: true});
if (location.pathname.endsWith('/playground.html')) {
    function ready() {
        const img = document.querySelector('#preview');
        if (img?.complete && img.naturalWidth && document.querySelector('#copy-code:enabled')
            && document.querySelector('#generated-code')?.textContent) {
            bench.ready = performance.now();
        } else requestAnimationFrame(ready);
    }
    requestAnimationFrame(ready);
}
"""

EDIT = """async value => {
    const field = document.querySelector('#content');
    const image = document.querySelector('#preview');
    const old = image.src;
    const start = performance.now();
    field.value = value;
    field.dispatchEvent(new Event('input', {bubbles: true}));
    if (image.hidden || old === image.src) throw Error('Missing preview update');
    await image.decode();
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    return performance.now() - start;
}"""


def builder(page, metrics):
    cdp = page.context.new_cdp_session(page)
    metrics["heapBeforeBytes"] = cdp.send("Runtime.getHeapUsage")["usedSize"]
    for length in (64, 300, 600):
        metrics[f"edit{length}Ms"] = page.evaluate(EDIT, "x" * length)
    page.evaluate(EDIT, "https://example.org/benchmark")
    for size in ("", "512", "2048"):
        button = page.locator(f'#download button[value="{size}"]')
        button.focus()
        start = time.perf_counter()
        with page.expect_download() as pending:
            page.keyboard.press("Enter")
        download = pending.value
        data = download.path().read_bytes()
        key = "png" + size if size else "svg"
        metrics[key + "ExportMs"] = (time.perf_counter() - start) * 1000
        if size:
            if not data.startswith(b"\x89PNG\r\n\x1a\n") or data[16:24] != int(size).to_bytes(4, "big") * 2:
                raise ValueError(f"Invalid {key}")
        elif b"<svg" not in data or b"</svg>" not in data:
            raise ValueError("Invalid SVG")
        metrics[key + "Bytes"] = len(data)
        download.delete()
    metrics["heapAfterBytes"] = cdp.send("Runtime.getHeapUsage")["usedSize"]


def measure(page, url, row):
    errors = row["errors"]
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    page.on("requestfailed", lambda r: errors.append(f"{r.failure} {r.url[:150]}"))
    page.add_init_script(INIT)
    page.goto(url, wait_until="load")
    if row["page"] == "playground":
        page.wait_for_function("() => bench.ready > 0")
    page.evaluate("document.fonts.ready.then(() => true)")
    page.wait_for_function("() => performance.getEntriesByName('first-contentful-paint').length")
    page.wait_for_timeout(500)
    metrics = row["metrics"]
    metrics.update(page.evaluate("""() => {
        const nav = performance.getEntriesByType('navigation')[0];
        const resources = performance.getEntriesByType('resource');
        return {loadMs: nav.loadEventEnd, domMs: nav.domContentLoadedEventEnd,
            fcpMs: performance.getEntriesByName('first-contentful-paint')[0].startTime,
            requests: resources.length + 1,
            transferBytes: resources.reduce((s, r) => s + r.transferSize, nav.transferSize),
            longTasks: bench.longTasks.length, maxLongTaskMs: Math.max(0, ...bench.longTasks),
            ...(bench.ready ? {builderReadyMs: bench.ready} : {})};
    }"""))
    if row["page"] == "playground":
        builder(page, metrics)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=3, choices=range(1, 21))
    parser.add_argument("--pages", nargs="+", choices=PAGES, default=PAGES)
    args = parser.parse_args()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    for name in args.pages:
        if not (SITE / f"{name}.html").is_file():
            raise SystemExit(f"Missing {name}.html. Run buildDocsSite first.")
    rows = []
    report = dict(commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                                text=True).strip(),
                  os=platform.platform(), runs=args.runs, files=inventory(), samples=rows, medians={})
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(SITE))) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                report["chromium"] = browser.version
                for width in (390, 1440):
                    for name in args.pages:
                        samples = []
                        for run in range(args.runs):
                            row = dict(page=name, width=width, run=run + 1, metrics={}, errors=[])
                            rows.append(row)
                            page = browser.new_page(viewport=dict(width=width, height=900),
                                                    color_scheme="light", service_workers="block")
                            try:
                                measure(page, f"http://127.0.0.1:{server.server_port}/{name}.html", row)
                            except Exception as exc:
                                row["errors"].append(f"{type(exc).__name__}: {exc}")
                            finally:
                                page.close()
                            if row["errors"]:
                                print(name, width, row["errors"], flush=True)
                            else:
                                samples.append(row["metrics"])
                            OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
                        if len(samples) == args.runs:
                            summary = {k: round(statistics.median(s[k] for s in samples), 2)
                                       for k in samples[0]}
                            report["medians"][f"{name}-{width}"] = summary
                            print(name, width, summary, flush=True)
                browser.close()
        finally:
            server.shutdown()
    report["failed"] = sum(bool(r["errors"]) for r in rows)
    OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Samples:", len(rows), "failed:", report["failed"], "report:", OUT)
    if report["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
