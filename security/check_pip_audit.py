"""Run pip-audit against the installed environment using a transparent exception policy.

- Always prints all discovered advisories honestly (never hides unresolved findings).
- Fails CI if any unapproved or newly introduced vulnerability is found.
- Fails CI if a documented exception is past its review_date.
"""

from datetime import date
import json
import os
from pathlib import Path
import subprocess
import sys

POLICY_PATH = Path(__file__).with_name("audit_policy.json")


def main() -> int:
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    today = date.today()
    exceptions = {}
    for entry in policy.get("approved_unresolved_advisories", []):
        review_date = date.fromisoformat(entry["review_date"])
        if today > review_date:
            print(
                f"ERROR: Exception for {entry['id']} ({entry['package']}) expired on {entry['review_date']}.",
                file=sys.stderr,
            )
            return 1
        exceptions[(entry["package"].lower(), entry["installed_version"], entry["id"])] = entry

    proc = subprocess.run(
        [sys.executable, "-m", "pip_audit", "-f", "json"],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode not in (0, 1):
        print(proc.stdout)
        print(proc.stderr, file=sys.stderr)
        return proc.returncode or 1

    audit_data = json.loads(proc.stdout)
    unexpected = []
    documented = []

    for dep in audit_data.get("dependencies", []):
        name = dep["name"]
        version = dep["version"]
        for vuln in dep.get("vulns", []):
            vid = vuln["id"]
            key = (name.lower(), version, vid)
            if key in exceptions:
                documented.append((name, version, vid, exceptions[key]))
            else:
                unexpected.append((name, version, vid, vuln.get("fix_versions", [])))

    summary_lines = ["## Continuous Vulnerability Audit (`pip-audit`)", ""]
    if documented:
        summary_lines.append(
            f"**Documented unresolved advisories ({len(documented)}):**"
        )
        for name, version, vid, exc in documented:
            line = (
                f"- `{name}=={version}`: `{vid}` ({', '.join(exc.get('aliases', []))}) "
                f"— Owner: `{exc['owner']}`, Review by: `{exc['review_date']}` "
                f"(`{exc['upstream_status']}`)"
            )
            print(f"UNRESOLVED (DOCUMENTED): {line}")
            summary_lines.append(line)
    else:
        summary_lines.append("No documented unresolved advisories remaining.")

    if unexpected:
        summary_lines.append("")
        summary_lines.append(f"**NEW / UNAPPROVED VULNERABILITIES ({len(unexpected)}):**")
        for name, version, vid, fixes in unexpected:
            line = f"- `{name}=={version}`: `{vid}` (fix versions: {fixes})"
            print(f"FAIL (UNAPPROVED): {line}", file=sys.stderr)
            summary_lines.append(line)
    else:
        summary_lines.append("")
        summary_lines.append("New / unapproved vulnerabilities: `0`")

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as fh:
            fh.write("\n".join(summary_lines) + "\n")

    return 1 if unexpected else 0


if __name__ == "__main__":
    raise SystemExit(main())
