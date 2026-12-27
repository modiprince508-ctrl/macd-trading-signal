"""Check PyPI, GitHub Releases, and GHSA-rr9w-vmjp-9cg9 for a patched Pillow release."""

import json
import os
import urllib.request

PYPI_URL = "https://pypi.org/pypi/pillow/json"
GH_RELEASES_URL = "https://api.github.com/repos/python-pillow/Pillow/releases?per_page=5"
GHSA_URL = "https://api.github.com/advisories/GHSA-rr9w-vmjp-9cg9"


def fetch_json(url: str) -> dict | list:
    req = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "macd-trading-signal-security-monitor",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> int:
    pypi = fetch_json(PYPI_URL)
    releases = fetch_json(GH_RELEASES_URL)
    ghsa = fetch_json(GHSA_URL)

    pypi_latest = pypi["info"]["version"]
    gh_latest = releases[0]["tag_name"] if releases else "unknown"
    vuln_info = (ghsa.get("vulnerabilities") or [{}])[0]
    first_patched = vuln_info.get("first_patched_version")
    vuln_range = vuln_info.get("vulnerable_version_range")

    candidate_available = bool(
        first_patched and pypi_latest != "13.0.0" and pypi_latest == first_patched
    )

    lines = [
        "## Weekly Pillow Advisory Monitor (`CVE-2026-137940` / `GHSA-rr9w-vmjp-9cg9`)",
        f"- PyPI latest Pillow: `{pypi_latest}`",
        f"- GitHub latest Pillow release: `{gh_latest}`",
        f"- Advisory vulnerable range: `{vuln_range}`",
        f"- Advisory first patched version: `{first_patched}`",
        f"- Verified patched release available: `{candidate_available}`",
    ]
    print("\n".join(lines))

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")

    gh_output = os.environ.get("GITHUB_OUTPUT")
    if gh_output:
        with open(gh_output, "a", encoding="utf-8") as fh:
            fh.write(f"candidate_available={'true' if candidate_available else 'false'}\n")
            fh.write(f"pypi_latest={pypi_latest}\n")
            fh.write(f"gh_latest={gh_latest}\n")
            fh.write(f"first_patched={first_patched or ''}\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
