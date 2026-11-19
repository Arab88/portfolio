"""Check every project; optionally execute notebooks in a temporary copy.

    python scripts/check_portfolio.py
    python scripts/check_portfolio.py --execute

The JSON report is local (.verification/report.json). Source notebooks and plots
are never overwritten. The Adult notebook may download its dataset from OpenML.
"""
import argparse
import csv
import hashlib
import importlib.metadata
import json
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = [
    ("cafes-2gis", "cafes_almaty.ipynb", "cafes_almaty.csv"),
    ("ozon-prices", "phone_prices.ipynb", "phones.csv"),
    ("credit-default", "credit_default.ipynb", "credit_default_raw.csv"),
    ("forest-fires", "forest_fires.ipynb", "forestfires.csv"),
    ("census-income", "census_income.ipynb", None),
]
PACKAGES = ["pandas", "numpy", "matplotlib", "scikit-learn", "statsmodels", "scipy", "nbconvert"]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inspect_project(root, folder, notebook, data_file):
    directory = root / folder
    result = {"project": folder, "issues": []}
    for filename in ["README.md", notebook, "key_plot.png"]:
        if not (directory / filename).is_file():
            result["issues"].append(f"Missing {filename}")
    path = directory / notebook
    if path.is_file():
        result["notebook_sha256"] = sha256(path)
        cells = json.loads(path.read_text(encoding="utf-8"))["cells"]
        code = [cell for cell in cells if cell["cell_type"] == "code" and "".join(cell["source"]).strip()]
        result["code_cells"] = len(code)
        result["executed_cells"] = sum(cell.get("execution_count") is not None for cell in code)
        result["figures"] = sum(
            "image/png" in output.get("data", {})
            for cell in code for output in cell.get("outputs", [])
        )
        if result["executed_cells"] != len(code):
            result["issues"].append("Some code cells have no saved execution")
        for index, cell in enumerate(code, 1):
            for output in cell.get("outputs", []):
                if output.get("output_type") == "error":
                    result["issues"].append(f"Code cell {index}: {output.get('ename')}: {output.get('evalue')}")
    if data_file:
        path = directory / "data" / data_file
        result["data_sha256"] = sha256(path)
        with path.open(encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
        result["rows"] = len(rows)
        result["columns"] = reader.fieldnames
        result["missing_values"] = {key: sum(not row[key] for row in rows) for key in reader.fieldnames}
        if not rows:
            result["issues"].append("Empty dataset")
        if folder == "cafes-2gis":
            ids = [row["id"] for row in rows]
            result["duplicate_ids"] = len(ids) - len(set(ids))
            result["review_count_sum"] = sum(int(row["review_count"] or 0) for row in rows)
            result["rating_count_sum"] = sum(int(row["rating_count"] or 0) for row in rows)
            pages = {int(row["page"]) for row in rows}
            result["missing_pages"] = sorted(set(range(1, max(pages, default=0) + 1)) - pages)
            if result["duplicate_ids"] or result["missing_pages"]:
                result["issues"].append("Duplicate place IDs or gaps in saved search pages")
    return result


def run_notebook(root, folder, notebook, timeout):
    started = time.monotonic()
    try:
        process = subprocess.run(
            [sys.executable, "-m", "jupyter", "nbconvert", "--to", "notebook", "--execute",
             f"--ExecutePreprocessor.timeout={timeout}", "--output", notebook, notebook],
            cwd=root / folder, capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {"passed": False, "seconds": round(time.monotonic() - started, 1), "error": "Notebook timeout"}
    result = {"passed": process.returncode == 0, "seconds": round(time.monotonic() - started, 1)}
    if not result["passed"]:
        result["error"] = (process.stderr + process.stdout)[-5000:]
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--execute", action="store_true", help="Run all five notebooks in a temporary copy")
    parser.add_argument("--timeout", type=int, default=1200, help="Maximum seconds per notebook (default: 1200)")
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be positive")
    report = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version.split()[0],
        "execution_requested": args.execute,
        "packages": {name: importlib.metadata.version(name) for name in PACKAGES},
        "projects": [],
    }
    with tempfile.TemporaryDirectory(prefix="portfolio-check-") as temporary:
        work = Path(temporary)
        for folder, notebook, data_file in PROJECTS:
            print(f"Checking {folder} ...", flush=True)
            try:
                result = inspect_project(ROOT, folder, notebook, data_file)
                if args.execute and not result["issues"]:
                    shutil.copytree(ROOT / folder, work / folder,
                                    ignore=shutil.ignore_patterns("__pycache__", ".ipynb_checkpoints"))
                    (work / folder / "key_plot.png").unlink()
                    result["execution"] = run_notebook(work, folder, notebook, args.timeout)
                    if result["execution"]["passed"]:
                        fresh = inspect_project(work, folder, notebook, data_file)
                        result["fresh_figures"] = fresh["figures"]
                        result["issues"].extend(fresh["issues"])
                    else:
                        result["issues"].append("Notebook execution failed (see execution.error)")
            except (OSError, ValueError, KeyError) as error:
                result = {"project": folder, "issues": [f"{type(error).__name__}: {error}"]}
            report["projects"].append(result)
            print(f"  {'FAIL' if result['issues'] else 'OK'}" +
                  (f" ({result['execution']['seconds']} s)" if "execution" in result else ""), flush=True)
    report["passed"] = all(not item["issues"] for item in report["projects"])
    output = ROOT / ".verification" / "report.json"
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{'PASS' if report['passed'] else 'FAIL'}: .verification/report.json", flush=True)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
