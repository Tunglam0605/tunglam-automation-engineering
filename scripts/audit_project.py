#!/usr/bin/env python3
"""Read-only checks of explicit project contracts. Not a semantic reviewer."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

STATUSES = ("PASS", "FAIL", "NOT RUN", "BLOCKED", "NOT APPLICABLE")


def contained(root, value):
    path = (root / value).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"Path outside project: {value}")
    return path


def source_files(root, paths):
    files = set()
    for value in paths:
        path = contained(root, value)
        if not path.exists():
            raise ValueError(f"Missing input: {value}")
        for candidate in ([path] if path.is_file() else path.rglob("*")):
            if candidate.is_file() and candidate.suffix.lower() in {
                ".h", ".hpp", ".c", ".cpp", ".cc", ".cxx"
            }:
                files.add(contained(root, candidate))
    return sorted(files)


def finding(rule, status, evidence):
    assert status in STATUSES
    return {"rule": rule, "status": status, "evidence": evidence}


def check_structure(root, spec):
    profile = spec.get("profile")
    if profile not in ("SMALL", "STANDARD", "COMPLEX"):
        return finding("ARCH-02", "BLOCKED", ["Declare valid profile"])
    roles = spec.get("roles", {})
    required = spec.get("required_roles", [])
    if not roles or not required:
        return finding("ARCH-02", "BLOCKED", ["Declare role paths and required roles"])
    errors = []
    evidence = []
    used = {}
    for role in required:
        values = roles.get(role, [])
        if not values:
            errors.append(f"Missing role: {role}")
        for value in values:
            p = contained(root, value)
            if not p.is_dir() or not any(x.is_file() for x in p.rglob("*")):
                errors.append(f"{role}: missing or empty directory {value}")
            else:
                if profile != "SMALL":
                    if p == root or p in used and used[p] != role:
                        errors.append(f"{role}: flat/shared role directory {value}")
                    used[p] = role
                evidence.append(f"{role}: {value}")
    return finding("ARCH-02", "FAIL" if errors else "PASS",
                   evidence + errors + ["Declared layout only; human validates role completeness"])


def check_dependencies(root, spec):
    rules = spec.get("forbidden_includes", [])
    if not rules:
        return finding("ARCH-03/09", "NOT RUN", ["No dependency assertions declared"])
    evidence, errors = [], []
    for rule in rules:
        files = source_files(root, rule["paths"])
        if not files or not rule["patterns"]:
            return finding("ARCH-03/09", "BLOCKED", ["Empty dependency scan scope or patterns"])
        patterns = [re.compile(p) for p in rule["patterns"]]
        for path in files:
            for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
                match = re.match(r'\s*#\s*include\s*[<"]([^>"]+)[>"]', line)
                if match and any(p.search(match.group(1)) for p in patterns):
                    errors.append(f"{path.relative_to(root)}:{number}: {match.group(1)}")
        evidence.append(f"Checked {len(files)} files against {rule['patterns']}")
    return finding("ARCH-03/09", "FAIL" if errors else "PASS",
                   evidence + errors + ["Direct includes only; review build graph and indirect dependencies"])


def check_style(root, spec, formatter):
    paths = spec.get("handwritten_sources", [])
    if not paths:
        return finding("STYLE-01", "NOT RUN", ["No handwritten source scope"])
    files = source_files(root, paths)
    if not files:
        return finding("STYLE-01", "BLOCKED", ["No C/C++ files in declared scope"])
    errors = []
    for path in files:
        text = path.read_bytes().decode("utf-8-sig")
        for n, line in enumerate(text.splitlines(), 1):
            if re.match(r"^ *\t", line) or line.rstrip() != line:
                errors.append(f"{path.relative_to(root)}:{n}: tab indent or trailing whitespace")
        if text and not text.endswith("\n"):
            errors.append(f"{path.relative_to(root)}: missing final newline")
    evidence = [f"Scanned {len(files)} explicit handwritten C/C++ files"]
    if formatter:
        for path in files:
            parents = [p for p in path.parents if p == root or p.is_relative_to(root)]
            if not any((p / name).is_file() for p in parents
                       for name in (".clang-format", "_clang-format")):
                return finding("STYLE-01", "FAIL" if errors else "BLOCKED",
                               evidence + errors + [f"No project formatter config for {path.relative_to(root)}"])
        try:
            version = subprocess.run([formatter, "--version"], capture_output=True,
                                     text=True, timeout=10, check=True)
            evidence.append(version.stdout.strip())
            for path in files:
                result = subprocess.run(
                    [formatter, "--style=file", "--dry-run", "--Werror", str(path)],
                    cwd=root, capture_output=True, text=True, timeout=30)
                if result.returncode:
                    errors.append(f"{path.relative_to(root)}: {result.stderr[:1000]}")
        except (OSError, subprocess.SubprocessError) as exc:
            return finding("STYLE-01", "FAIL" if errors else "BLOCKED", evidence + errors + [str(exc)])
    else:
        evidence.append("clang-format NOT RUN; supply --formatter with compatible project config")
    return finding("STYLE-01", "FAIL" if errors else "PASS" if formatter else "NOT RUN",
                   evidence + errors + ["Semantic comments, naming, alignment and API contracts require human review"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("contract", type=Path)
    parser.add_argument("--formatter", help="Optional clang-format executable; dry-run only")
    args = parser.parse_args()
    root = args.root.resolve()
    try:
        spec = json.loads(args.contract.read_text(encoding="utf-8-sig"))
        if not isinstance(spec, dict):
            raise ValueError("Contract must be a JSON object")
        results = []
        for rule, check in [
            ("ARCH-02", lambda: check_structure(root, spec)),
            ("ARCH-03/09", lambda: check_dependencies(root, spec)),
            ("STYLE-01", lambda: check_style(root, spec, args.formatter)),
        ]:
            try:
                results.append(check())
            except (OSError, ValueError, TypeError, KeyError, re.error) as exc:
                results.append(finding(rule, "BLOCKED", [str(exc)]))
    except (OSError, ValueError, TypeError, KeyError, re.error) as exc:
        results = [finding("INPUT", "BLOCKED", [str(exc)])]
    print(json.dumps({"scope": "mechanical checks only; not full compliance",
                      "root": str(root), "results": results}, ensure_ascii=False, indent=2))
    if any(r["status"] == "FAIL" for r in results):
        return 1
    return 2 if any(r["status"] in ("BLOCKED", "NOT RUN") for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
