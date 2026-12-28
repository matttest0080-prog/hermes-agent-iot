"""Independent core/optional dependency and reviewed CVE policies."""
import tomllib
from pathlib import Path

from packaging.requirements import Requirement
from packaging.version import Version

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_test_dependencies_are_group_only_in_manifest_and_lock():
    manifest = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    lock = tomllib.loads((REPO_ROOT / "uv.lock").read_text(encoding="utf-8"))
    hermes = next(package for package in lock["package"] if package["name"] == manifest["project"]["name"])
    assert manifest["tool"]["uv"]["default-groups"] == []
    assert "dev" in manifest["dependency-groups"]
    assert "dev" not in manifest["project"]["optional-dependencies"]
    assert "dev" in hermes["dev-dependencies"]
    assert "dev" not in hermes.get("optional-dependencies", {})


def test_core_and_optional_speech_dependencies():
    project = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    core = {Requirement(dep).name for dep in project["dependencies"]}
    assert "packaging" in core  # Runtime code imports it directly, not transitively.
    assert "faster-whisper" not in core
    assert "faster-whisper" in {
        Requirement(dep).name for dep in project["optional-dependencies"]["stt-whisper"]
    }


def test_starlette_server_pins_and_lock_exclude_cve_2026_48710():
    # BadHost's reviewed fixed boundary is independent of today's exact pin.
    floor = Version("1.0.1")
    metadata = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    lock = tomllib.loads((REPO_ROOT / "uv.lock").read_text(encoding="utf-8"))
    found = set()
    for extra, specs in metadata["project"]["optional-dependencies"].items():
        for requirement in map(Requirement, specs):
            if requirement.name != "starlette":
                continue
            pins = list(requirement.specifier)
            assert len(pins) == 1 and pins[0].operator == "==", (extra, requirement)
            assert Version(pins[0].version) >= floor, (extra, requirement)
            found.add(extra)
    assert {"web", "mcp", "computer-use"} <= found
    dev = [req for req in map(Requirement, metadata["dependency-groups"]["dev"])
           if req.name == "starlette"]
    assert len(dev) == 1
    pins = list(dev[0].specifier)
    assert len(pins) == 1 and pins[0].operator == "==" and Version(pins[0].version) >= floor
    versions = [Version(row["version"]) for row in lock["package"] if row["name"] == "starlette"]
    assert versions and all(version >= floor for version in versions)


def test_osv_cve_2026_126360_and_126347_fixes_remain_locked():
    metadata = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    lock = tomllib.loads((REPO_ROOT / "uv.lock").read_text(encoding="utf-8"))
    extras = metadata["project"]["optional-dependencies"]
    otlp = {Requirement(dep).name: Requirement(dep) for dep in extras["otlp"]}
    for name in ("opentelemetry-sdk", "opentelemetry-exporter-otlp-proto-http"):
        pins = list(otlp[name].specifier)
        assert len(pins) == 1 and pins[0].operator == "=="
        assert Version(pins[0].version) >= Version("1.45.2")

    packages = {row["name"]: Version(row["version"]) for row in lock["package"]}
    minimum_versions = {
        "opentelemetry-api": "1.45.2",
        "opentelemetry-sdk": "1.45.2",
        "opentelemetry-exporter-otlp-proto-http": "1.45.2",
        "opentelemetry-instrumentation": "0.66b2",
        "opentelemetry-instrumentation-aiohttp-client": "0.66b2",
        "opentelemetry-semantic-conventions": "0.66b2",
        "opentelemetry-util-http": "0.66b2",
    }
    for package, minimum in minimum_versions.items():
        assert packages[package] >= Version(minimum), (package, packages[package])
    assert packages["tornado"] >= Version("6.6.1")

    age_exemptions = metadata["tool"]["uv"]["exclude-newer-package"]
    # The universal lock can carry more than one tornado row (the fork's termux/android
    # extra resolves 6.6 there); the age exemption names the newest, so assert on that.
    tornado = max((row for row in lock["package"] if row["name"] == "tornado"),
                  key=lambda row: Version(row["version"]))
    uploads = [tornado["sdist"]["upload-time"]] if "sdist" in tornado else []
    uploads += [wheel["upload-time"] for wheel in tornado.get("wheels", [])]
    latest_upload = max(uploads)
    # uv's cutoff is exclusive, so the exemption must be at or after the newest artifact.
    assert age_exemptions["tornado"] >= latest_upload
    assert not {
        "opentelemetry-api",
        "opentelemetry-sdk",
        "opentelemetry-exporter-otlp-proto-http",
    } & age_exemptions.keys()

    for profile in ("minimal", "iot", "rag", "full", "dev"):
        text = (REPO_ROOT / f"requirements/pi2/{profile}.lock").read_text(encoding="utf-8")
        pins = [
            line.split("==", 1)[1].split()[0]
            for line in text.splitlines()
            if line.startswith("opentelemetry-api==")
        ]
        assert pins and all(Version(pin) >= Version("1.45.2") for pin in pins), (profile, pins)


CA_TRUST_PACKAGES = {"certifi"}
# Temporary quarantine exemptions for reviewed releases inside the 3-day window.
# Each entry maps package -> (reviewed_version, fixed_utc_cutoff_rfc3339).
# Pinning a fixed cutoff right after the reviewed upload-time (never `false`)
# ensures uv rejects any newer release until the exemption is removed.
# Remove each entry once its release is >= 3 days old.
TEMPORARY_RELEASE_AGE_EXEMPTIONS: dict[str, tuple[str, str]] = {}


def test_every_dependency_is_held_to_one_fourteen_day_release_age():
    """The fork holds deps to a 14-day release age, with per-package exemptions.

    Upstream v0.22.2 locks at >= 3 days and drops the exemption table; the fork keeps the
    wider 14-day window plus ``exclude-newer-package``, because the exemptions are what keep
    Pi2/ARMv7 installs alive behind mirrors that publish no upload dates (see the block in
    pyproject.toml). The check runs at lock time only, so users never need a mirror that
    serves upload times.
    """
    manifest = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    uv = manifest["tool"]["uv"]
    lock = tomllib.loads((REPO_ROOT / "uv.lock").read_text(encoding="utf-8"))
    assert uv["exclude-newer"] == "14 days"
    assert "exclude-newer-package" in uv
    assert lock["options"].get("exclude-newer-span") == "P14D"
    assert "exclude-newer-package" in lock["options"]


def test_httpx2_pins_and_lock_exclude_ghsa_7mj9_2mp8_4m2p_family():
    # 2.12.0 is the first httpx2/httpcore2 release clear of GHSA-7mj9-2mp8-4m2p,
    # GHSA-f2fp-rgf2-35cp, GHSA-h4x7-gw46-3wm6, GHSA-pf96-p4fj-6566 and
    # GHSA-8xx6-hgc6-gc2m; the boundary is independent of today's exact pin.
    floor = Version("2.12.0")
    metadata = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    lock = tomllib.loads((REPO_ROOT / "uv.lock").read_text(encoding="utf-8"))
    declared = dict(metadata["project"]["optional-dependencies"])
    declared["group:dev"] = metadata["dependency-groups"]["dev"]
    found = set()
    for where, specs in declared.items():
        for requirement in map(Requirement, specs):
            if requirement.name != "httpx2":
                continue
            pins = list(requirement.specifier)
            assert len(pins) == 1 and pins[0].operator == "==", (where, requirement)
            assert Version(pins[0].version) >= floor, (where, requirement)
            found.add(where)
    assert {"mcp", "computer-use", "group:dev"} <= found
    for name in ("httpx2", "httpcore2"):
        versions = [Version(row["version"]) for row in lock["package"] if row["name"] == name]
        assert versions and all(version >= floor for version in versions), (name, versions)
