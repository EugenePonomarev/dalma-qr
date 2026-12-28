"""Check unsigned release publications in a fresh local Maven repository."""
import json
import zipfile
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

GROUP = "io.github.eugeneponomarev"
PROJECT = "https://github.com/EugenePonomarev/dalma-qr"
CORE = "dalma-qr-core"
TARGETS = {"android", "jvm", "js", "wasmjs", "iosx64", "iosarm64", "iossimulatorarm64"}
ADAPTERS = {"dalma-qr-android-view": {CORE, CORE + "-android"},
            "dalma-qr-compose": {"dalma-qr-android-view"}}


def require(condition, reason):
    if not condition:
        raise SystemExit(reason)


def check_archive(path, required=()):
    try:
        with zipfile.ZipFile(path) as archive:
            bad = archive.testzip()
            require(bad is None, f"{path}: corrupt entry {bad}")
            entries = {i.filename for i in archive.infolist() if i.file_size}
            for name in required:
                require(name in entries, f"{path}: missing or empty {name}")
            return entries
    except zipfile.BadZipFile as error:
        raise SystemExit(f"{path}: {error}") from error


def verify(repository, version):
    base = repository.joinpath(*GROUP.split("."))
    module = base / CORE / version / f"{CORE}-{version}.module"
    require(module.is_file(), f"Missing Gradle metadata: {module}")
    metadata = json.loads(module.read_text(encoding="utf-8"))
    component = metadata["component"]
    require((component["group"], component["module"], component["version"]) ==
            (GROUP, CORE, version), f"Unexpected root component: {component}")
    targets = set()
    for variant in metadata["variants"]:
        ref = variant.get("available-at")
        if ref:
            name = ref["module"]
            require(ref["group"] == GROUP and ref["version"] == version
                    and name.startswith(CORE + "-"), f"Unexpected target {ref}")
            targets.add(name)
    names = {name[len(CORE) + 1:].lower().replace("-", "") for name in targets}
    require(TARGETS <= names, f"Missing Gradle metadata links: {sorted(TARGETS - names)}")
    artifacts = {CORE, *ADAPTERS} | targets
    for artifact in sorted(artifacts):
        directory = base / artifact / version
        stem = artifact + "-" + version

        def file(suffix):
            path = directory / (stem + suffix)
            require(path.is_file() and path.stat().st_size, f"Missing or empty: {path}")
            return path

        pom = ET.parse(file(".pom")).getroot()

        def field(path, node=pom):
            return node.findtext("/".join("{*}" + part for part in path.split("/")), "").strip()

        coords = (field("groupId"), field("artifactId"), field("version"))
        require(coords == (GROUP, artifact, version), f"Wrong coordinates for {artifact}: {coords}")
        for key in ("name", "description", "url", "licenses/license/name", "licenses/license/url",
                    "developers/developer/name", "scm/url", "scm/connection", "scm/developerConnection"):
            require(field(key), f"{artifact}: missing POM field {key}")

        for key in ("url", "scm/url"):
            require(field(key) == PROJECT, f"{artifact}: wrong {key}: {field(key)}")
        for key in ("scm/connection", "scm/developerConnection"):
            require(field(key).endswith("github.com/EugenePonomarev/dalma-qr.git"),
                    f"{artifact}: wrong {key}: {field(key)}")
        require(field("licenses/license/name") == "MIT License", f"{artifact}: wrong license")

        if artifact in ADAPTERS:
            deps = pom.findall("{*}dependencies/{*}dependency")
            internal = [(field("groupId", d), field("artifactId", d), field("version", d))
                        for d in deps if field("groupId", d) == GROUP or
                        field("artifactId", d).startswith(("dalma-qr-", "qrcode-"))]
            require(internal and all(g == GROUP and a in ADAPTERS[artifact] and v == version
                                     for g, a, v in internal),
                    f"{artifact}: unexpected internal dependencies {internal}")
        android = artifact in ADAPTERS or artifact == CORE + "-android"
        if android:
            check_archive(file(".aar"), ("AndroidManifest.xml", "classes.jar"))
        elif artifact in (CORE, CORE + "-jvm"):
            check_archive(file(".jar"))
        else:
            file(".klib")
        if android or artifact in (CORE, CORE + "-jvm"):
            sources = check_archive(file("-sources.jar"))
            require(any(name.endswith((".kt", ".java")) for name in sources),
                    f"{artifact}: no sources in sources JAR")
            check_archive(file("-javadoc.jar"))
        print("OK", ":".join(coords))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python3 scripts/verify-central-local.py REPOSITORY VERSION")
    verify(Path(sys.argv[1]), sys.argv[2])
