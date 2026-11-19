"""
Step 6: Career path analysis — common transitions between roles/titles.
Run: python model/career_path.py

Descriptive analysis: what do career paths look like?
"""
import json
import re
import sys
import io
from pathlib import Path
from collections import Counter, defaultdict

if sys.stdout.encoding != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SRC = Path(__file__).parent / "out" / "profiles_labeled.json"
OUT = Path(__file__).parent / "out" / "career_paths.json"

TITLE_MAP = {
    "intern": "Intern",
    "junior": "Junior Dev",
    "developer": "Developer",
    "engineer": "Developer",
    "programmer": "Developer",
    "analyst": "Analyst",
    "designer": "Designer",
    "manager": "Manager",
    "lead": "Lead",
    "senior": "Senior Dev",
    "head": "Head/Director",
    "director": "Head/Director",
    "cto": "C-level",
    "ceo": "C-level",
    "coo": "C-level",
    "cfo": "C-level",
    "vp": "VP",
    "founder": "Founder",
    "co-founder": "Founder",
    "consultant": "Consultant",
    "architect": "Architect",
    "product manager": "PM",
    "project manager": "PM",
    "data scientist": "Data Scientist",
    "data analyst": "Data Analyst",
    "data engineer": "Data Engineer",
    "qa": "QA",
    "tester": "QA",
    "devops": "DevOps",
    "recruiter": "Recruiter",
    "student": "Student",
    "teacher": "Teacher",
    "professor": "Teacher",
    "research": "Researcher",
}


def normalize_title(title):
    if not title:
        return None
    t = title.lower().strip()
    for kw, label in TITLE_MAP.items():
        if kw in t:
            return label
    return None


def extract_career_path(profile):
    exp = profile.get("experience", [])
    if not exp:
        return []
    path = []
    for e in reversed(exp):
        title = normalize_title(e.get("title", ""))
        if title and (not path or path[-1] != title):
            path.append(title)
    return path


def main():
    raw = json.loads(SRC.read_text(encoding="utf-8"))
    print(f"Profiles: {len(raw)}")

    transitions = Counter()
    paths = []
    path_lens = []

    for p in raw:
        path = extract_career_path(p)
        if len(path) >= 2:
            paths.append(path)
            path_lens.append(len(path))
            for i in range(len(path) - 1):
                transitions[(path[i], path[i + 1])] += 1

    print(f"Profiles with 2+ career steps: {len(paths)}")
    if path_lens:
        print(f"Avg path length: {sum(path_lens)/len(path_lens):.1f}")

    print(f"\n{'='*60}")
    print("TOP 25 CAREER TRANSITIONS (from → to)")
    print(f"{'='*60}")
    for (src, dst), cnt in transitions.most_common(25):
        bar = "#" * (cnt * 30 // transitions.most_common(1)[0][1])
        print(f"  {cnt:4d}  {bar:30s}  {src} → {dst}")

    # Where do roles come FROM?
    print(f"\n{'='*60}")
    print("WHAT COMES BEFORE EACH ROLE?")
    print(f"{'='*60}")
    before = defaultdict(Counter)
    for (src, dst), cnt in transitions.items():
        before[dst][src] += cnt

    for role in sorted(before, key=lambda r: -sum(before[r].values())):
        total = sum(before[role].values())
        if total < 5:
            continue
        top3 = before[role].most_common(3)
        sources = ", ".join(f"{s} ({c})" for s, c in top3)
        print(f"  {role:16s} [{total:3d}] ← {sources}")

    # Where do roles GO?
    print(f"\n{'='*60}")
    print("WHERE DOES EACH ROLE GO NEXT?")
    print(f"{'='*60}")
    after = defaultdict(Counter)
    for (src, dst), cnt in transitions.items():
        after[src][dst] += cnt

    for role in sorted(after, key=lambda r: -sum(after[r].values())):
        total = sum(after[role].values())
        if total < 5:
            continue
        top3 = after[role].most_common(3)
        targets = ", ".join(f"{t} ({c})" for t, c in top3)
        print(f"  {role:16s} [{total:3d}] → {targets}")

    # Common full paths
    print(f"\n{'='*60}")
    print("COMMON CAREER PATHS (3+ steps)")
    print(f"{'='*60}")
    full_paths = Counter()
    for path in paths:
        if len(path) >= 3:
            full_paths[" → ".join(path[:5])] += 1

    for path_str, cnt in full_paths.most_common(15):
        if cnt >= 2:
            print(f"  {cnt:3d}  {path_str}")

    # Save
    output = {
        "transitions": [{"from": s, "to": d, "count": c} for (s, d), c in transitions.most_common()],
        "n_profiles_with_paths": len(paths),
        "avg_path_length": round(sum(path_lens) / len(path_lens), 1) if path_lens else 0,
    }
    OUT.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved: {OUT}")


if __name__ == "__main__":
    main()
