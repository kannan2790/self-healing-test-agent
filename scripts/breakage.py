"""Apply or reset a breakage listed in breakages/catalog.yaml.

Usage:
  python scripts/breakage.py list          (the 8 core cases)
  python scripts/breakage.py list all      (every case)
  python scripts/breakage.py apply st-01
  python scripts/breakage.py reset

"apply" takes ONLY the app/ changes made on the breakage branch and lays them
over your current checkout, so the latest tests, page objects and config on
main are always the ones being run.
"""
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "breakages" / "catalog.yaml"


def git(*args: str, stdin: bytes | None = None) -> bytes:
    result = subprocess.run(["git", *args], cwd=ROOT, input=stdin, capture_output=True)
    if result.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed:\n{result.stderr.decode(errors='replace')}")
    return result.stdout


def git_ok(*args: str) -> bool:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True).returncode == 0


def load_catalog() -> list[dict]:
    return yaml.safe_load(CATALOG.read_text(encoding="utf-8")) or []


def find(case_id: str) -> dict:
    for case in load_catalog():
        if case["id"] == case_id:
            return case
    sys.exit(f"Unknown breakage id '{case_id}'. See: python scripts/breakage.py list")


def resolve_branch(branch: str) -> str:
    """Use the local branch if it exists, otherwise fetch it from GitHub."""
    if git_ok("rev-parse", "--verify", "--quiet", branch):
        return branch
    git("fetch", "--quiet", "origin", branch)
    return f"origin/{branch}"


def app_is_clean() -> bool:
    return git("status", "--porcelain", "--", "app").strip() == b""


def cmd_list(show_all: bool = False) -> None:
    for case in load_catalog():
        if show_all or case.get("set") == "core":
            desc = " ".join(str(case["description"]).split())
            print(f"{case['id']:7} {case['category']:11} {desc}")


def cmd_apply(case_id: str) -> None:
    case = find(case_id)
    if not app_is_clean():
        sys.exit("app/ already has changes. Run first: python scripts/breakage.py reset")
    ref = resolve_branch(case["branch"])
    # Three dots = only what changed ON the breakage branch since it split from here.
    patch = git("diff", f"HEAD...{ref}", "--", "app")
    if not patch.strip():
        sys.exit(f"{case['branch']} has no changes under app/. Nothing to apply.")
    git("apply", "--whitespace=nowarn", stdin=patch)
    print(f"Applied {case_id} ({case['category']}): {case['description']}")
    print("Undo with: python scripts/breakage.py reset")


def cmd_reset() -> None:
    git("checkout", "HEAD", "--", "app")
    git("clean", "-fdq", "--", "app")  # remove files a breakage added
    print("app/ restored to the committed version.")


def main() -> None:
    args = sys.argv[1:]
    if args == ["list"]:
        cmd_list()
    elif args == ["list", "all"]:
        cmd_list(show_all=True)
    elif len(args) == 2 and args[0] == "apply":
        cmd_apply(args[1])
    elif args == ["reset"]:
        cmd_reset()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
