"""Run the three bundled examples locally, with no API keys or network calls."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

BASE = Path(__file__).resolve().parent / "skills"


def call(skill, script, *args, expect=0):
    result = subprocess.run([sys.executable, BASE / skill / "scripts" / script, *args],
                            capture_output=True, text=True)
    if result.returncode != expect:
        raise SystemExit(result.stdout + result.stderr or f"{skill} failed")
    return result


def demo(out, full):
    out.mkdir(parents=True, exist_ok=False)
    library = "alpha-factor-library"
    for name in (["all-us", "all-hk", "us-with-benchmark"] if full else ["compute_input"]):
        target = out / name
        call(library, "compute_alpha_factors.py", "--input", BASE / library / "examples" / (name+".json"),
             "--output", target)
        report = json.loads((target / "alpha_compute_summary.json").read_text())
        count = sum(report["finite_factor_counts"].values())
        print(f"{name}: {count} factors with finite values, {report['skipped_count']} skipped")
    call("backtest-bias-audit", "run_backtest.py", "--out", out / "audit",
         "--mc-paths", "200" if full else "0")
    stats = json.loads((out / "audit/audit.json").read_text())
    print(f"Selected {stats['window']} days. Train {stats['train_net']:.2f}, holdout {stats['holdout_net']:.2f}")
    for name, status in [("ideas", 0), ("rejected", 1)]:
        dest = out / (name+".json")
        call("doc-to-alpha", "generate_alphas.py", "--alphas",
             BASE / "doc-to-alpha/examples" / (name+".json"), "--output", dest,
             *(["--evidence", BASE / "doc-to-alpha/examples/note.txt"] if name == "ideas" else ["--correction-context"]),
             expect=status)
        checks = json.loads(dest.read_text())
        print(f"{name}: {checks['passed']} accepted, {checks['failed']} rejected")
    print(out.resolve())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--out", type=Path, help="New output directory")
    args = parser.parse_args()
    from datetime import datetime
    demo(args.out or Path("outputs") / datetime.now().strftime("%Y%m%d-%H%M%S-%f"), args.full)
