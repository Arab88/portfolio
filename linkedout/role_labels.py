"""
Step 2: Assign role labels from headline keywords.
Run: python model/role_labels.py

Reads eda/profiles_clean.json -> adds 'role' field -> writes model/profiles_labeled.json
"""
import json
import re
import sys
import io
from pathlib import Path
from collections import Counter

SRC = Path(__file__).parent.parent / "eda" / "profiles_clean.json"
OUT_DIR = Path(__file__).parent / "out"
OUT = OUT_DIR / "profiles_labeled.json"

ROLE_PATTERNS = [
    ("frontend",       re.compile(r"\bfront[\s-]?end\b|\bui\s+developer\b|\bui/ux\b", re.I)),
    ("backend",        re.compile(r"\bback[\s-]?end\b", re.I)),
    ("fullstack",      re.compile(r"\bfull[\s-]?stack\b", re.I)),
    ("mobile",         re.compile(r"\bmobile\b|\bios\b|\bandroid\b|\bflutter\b|\breact\s*native\b", re.I)),
    ("devops",         re.compile(r"\bdevops\b|\bsre\b|\bsite\s+reliability\b|\binfrastructure\b|\bplatform\s+engineer\b|\bnetwork\s+engineer\b|\bcloud\s+(?:\w+\s+)?engineer\b", re.I)),
    ("data_scientist", re.compile(r"\bdata\s+scien\w*\b|\bml\s+engineer\b|\bmachine\s+learning\b|\bai\s+engineer\b|\bnlp\b|\bcomputer\s+vision\b|\bmlops\b|\bgenai\b|\bml/ai\b|\bllmops\b", re.I)),
    ("data_analyst",   re.compile(r"\bdata\s+analyst\b|\bbi\s+analyst\b|\bbusiness\s+intelligence\b|\banalytics\b", re.I)),
    ("data_engineer",  re.compile(r"\bdata\s+engineer\b|\betl\b|\bdata\s+platform\b", re.I)),
    ("qa",             re.compile(r"\ba?qa\b|\bquality\s+assurance\b|\btester\b|\btesting\b|\bsdet\b", re.I)),
    ("security",       re.compile(r"\bsecurity\b|\bcyber\b|\binfosec\b|\bpentest\b", re.I)),
    ("designer",       re.compile(r"\bdesigner\b|\bux\b|\bui\b|\bgraphic\b|\bпродуктовый\s+дизайн", re.I)),
    ("pm",             re.compile(r"\bproduct\s+manager\b|\bproject\s+manager\b|\bscrum\s+master\b|\bproduct\s+owner\b|\bpm\b", re.I)),
    ("recruiter",      re.compile(r"\brecruit\w*\b|\bhr\b|\bhuman\s+resource\b|\btalent\b|\bpeople\s+partner\b", re.I)),
    ("marketing",      re.compile(r"\bmarketing\b|\bgrowth\b|\bsmm\b|\bcontent\s+manager\b|\bcopywriter\b", re.I)),
    ("founder",        re.compile(r"\bfounder\b|\bco[\s-]?founder\b|\bentrepreneur\b|\bсооснователь\b|\bоснователь\b", re.I)),
    ("student",        re.compile(r"\bstudent\b|\bстудент\b|\bучащийся\b", re.I)),
    ("hardware",       re.compile(r"\bmechanical\b|\belectrical\b|\belectronic\b|\bcivil\b|\bstructural\b|\bmining\b|\bmanufacturing\b|\bscada\b|\bplc\b|\bfield\s+service\b|\bhardware\b|\bembedded\b|\bjoint\s+integrity\b|\bpetroleum\b|\bchemical\s+engineer", re.I)),
    ("swe",            re.compile(r"\bsoftware\s+engineer\b|\bsoftware\s+developer\b|\bprogrammer\b|\bразработчик\b|\bdeveloper\b|\bengineer\b", re.I)),
]


def classify_role(headline):
    if not headline:
        return "unknown"
    for role, pat in ROLE_PATTERNS:
        if pat.search(headline):
            return role
    return "unknown"


def main():
    raw = json.loads(SRC.read_text(encoding="utf-8"))
    print(f"Profiles: {len(raw)}")

    for p in raw:
        p["role"] = classify_role(p.get("headline", ""))

    roles = Counter(p["role"] for p in raw)
    print(f"\nRole distribution:")
    for role, cnt in roles.most_common():
        pct = 100 * cnt / len(raw)
        bar = "#" * (cnt * 30 // roles.most_common(1)[0][1])
        print(f"  {cnt:4d} ({pct:4.1f}%)  {bar:30s}  {role}")

    labeled = sum(1 for p in raw if p["role"] != "unknown")
    print(f"\nLabeled: {labeled}/{len(raw)} ({100*labeled/len(raw):.0f}%)")

    OUT_DIR.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    if sys.stdout.encoding != "utf-8":
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    main()
