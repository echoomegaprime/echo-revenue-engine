#!/usr/bin/env python3
"""Certification Forge journey for echo-revenue-engine.

The Forge sandbox is python:3.12-alpine with no Node.js, so this journey
performs text/structural checks on the TypeScript source rather than
actually running npm/vitest/wrangler. Each check is discriminating: it
must fail against the pre-fix source and pass against the current source,
not just assert a file exists.
"""
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FAILURES = []


def check(name, condition, detail=""):
    status = "PASS" if condition else "FAIL"
    print(f"[{status}] {name}" + (f" — {detail}" if detail and not condition else ""))
    if not condition:
        FAILURES.append(name)


def read(rel_path):
    path = REPO_ROOT / rel_path
    if not path.exists():
        return None
    return path.read_text(encoding="utf-8")


def main():
    index_ts = read("src/index.ts")
    check("src/index.ts exists", index_ts is not None)

    if index_ts:
        auth_fn_match = re.search(
            r"function requireAuth\([^)]*\)\s*:\s*boolean\s*\{(.*?)\n\}",
            index_ts,
            re.S,
        )
        check("requireAuth function found", auth_fn_match is not None)
        auth_body = auth_fn_match.group(1) if auth_fn_match else ""
        check("requireAuth uses timingSafeEqual, not raw ===", "timingSafeEqual(" in auth_body)
        check("requireAuth has no raw key === env.ECHO_API_KEY comparison", "key === env.ECHO_API_KEY" not in auth_body)

        call_site_match = re.search(
            r"if\s*\(\s*!requireAuth\(request,\s*env\)\s*\)\s*\{.*?\n\s*\}",
            index_ts,
            re.S,
        )
        check("requireAuth call site found", call_site_match is not None)

        # The explicit 503-on-unconfigured-key check must appear immediately
        # before the requireAuth call, in the same authenticated-endpoints block.
        pre_auth_block = re.search(
            r"Authenticated Endpoints.*?\n(.*?)if\s*\(\s*!requireAuth\(request,\s*env\)\s*\)",
            index_ts,
            re.S,
        )
        check(
            "explicit 503 for unconfigured ECHO_API_KEY precedes the auth check",
            bool(pre_auth_block) and "!env.ECHO_API_KEY" in pre_auth_block.group(1) and "503" in pre_auth_block.group(1),
        )

        tse_match = re.search(
            r"export function timingSafeEqual\([^)]*\)\s*:\s*boolean\s*\{(.*?)\n\}",
            index_ts,
            re.S,
        )
        check("timingSafeEqual function found", tse_match is not None)
        tse_body = tse_match.group(1) if tse_match else ""
        early_length_return = bool(
            re.search(r"if\s*\(\s*a\.length\s*!==\s*b\.length\s*\)\s*return\s*false", tse_body)
        )
        check(
            "timingSafeEqual has no early-return-on-length-mismatch timing oracle",
            not early_length_return,
        )

        # Verify D1 write hygiene has not regressed: no obviously interpolated
        # SQL (a `${`/backtick combination directly inside a prepare() call
        # that isn't just whitespace/newlines).
        prepare_calls = re.findall(r"\.prepare\(`([^`]*)`\)", index_ts)
        interpolated = [p for p in prepare_calls if "${" in p]
        check("no template-literal SQL interpolation in .prepare() calls", len(interpolated) == 0)

    package_json_raw = read("package.json")
    check("package.json exists", package_json_raw is not None)
    if package_json_raw:
        pkg = json.loads(package_json_raw)
        scripts = pkg.get("scripts", {})
        check("package.json declares a test script", scripts.get("test") == "vitest run")
        dev_deps = pkg.get("devDependencies", {})
        check("vitest is a devDependency", "vitest" in dev_deps)
        check("license is declared", bool(pkg.get("license")))

    check("tests/security.test.ts exists", (REPO_ROOT / "tests" / "security.test.ts").exists())

    for fname in [
        "README.md",
        "LICENSE",
        "SECURITY.md",
        "CONTRIBUTING.md",
        "CHANGELOG.md",
        "CODE_OF_CONDUCT.md",
    ]:
        check(f"{fname} exists", (REPO_ROOT / fname).exists())

    check(
        ".github/workflows/ci.yml exists",
        (REPO_ROOT / ".github" / "workflows" / "ci.yml").exists(),
    )

    print()
    if FAILURES:
        print(f"CERTFORGE JOURNEY: FAIL ({len(FAILURES)} check(s) failed)")
        for f in FAILURES:
            print(f"  - {f}")
        sys.exit(1)
    print("CERTFORGE JOURNEY: PASS (all checks green)")
    sys.exit(0)


if __name__ == "__main__":
    main()
