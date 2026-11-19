"""
Step 5: Seniority predictor — predict career level from numeric features.
Run: python model/seniority_predictor.py

Uses profiles_labeled.json, trains on numeric features (not skills).
"""
import json
import sys
import io
from pathlib import Path
from collections import Counter

if sys.stdout.encoding != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SRC = Path(__file__).parent / "out" / "profiles_labeled.json"
LEVEL_NAMES = {0: "Intern", 1: "Junior", 2: "Middle", 3: "Senior", 4: "Head", 5: "VP/C-level"}


def features(p):
    return [
        p.get("total_exp_months", 0),
        len(p.get("experience", [])),
        len(p.get("skills", [])),
        len(p.get("education", [])),
        p.get("certifications_count", 0),
        p.get("publications_count", 0),
        p.get("volunteer_count", 0),
        p.get("projects_count", 0),
        len(p.get("about", "")),
        len(p.get("languages", [])),
        1 if p.get("premium") else 0,
        1 if p.get("has_photo") else 0,
        1 if p.get("has_banner") else 0,
        p.get("career_progression", 0),
    ]


FEATURE_NAMES = [
    "exp_months", "n_positions", "n_skills", "n_education",
    "certs", "publications", "volunteer", "projects",
    "about_len", "n_languages", "premium", "has_photo", "has_banner",
    "career_progression",
]


def main():
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.model_selection import cross_val_predict, StratifiedKFold
    from sklearn.metrics import classification_report, accuracy_score

    raw = json.loads(SRC.read_text(encoding="utf-8"))

    labeled = [p for p in raw if p.get("max_level", -1) >= 0]
    print(f"Profiles with known seniority: {len(labeled)}")
    print(f"Level distribution:")
    dist = Counter(p["max_level"] for p in labeled)
    for lvl in sorted(dist):
        print(f"  {LEVEL_NAMES.get(lvl, '?'):12s} ({lvl}): {dist[lvl]:4d}")

    # Merge 0+1 as "junior" and 2 as "mid" (too few samples for separate classes)
    def coarse_level(lvl):
        if lvl <= 1:
            return "junior"
        if lvl == 2:
            return "mid"
        if lvl == 3:
            return "senior"
        if lvl == 4:
            return "head"
        return "exec"

    X = [features(p) for p in labeled]
    y = [coarse_level(p["max_level"]) for p in labeled]

    print(f"\nCoarse levels: {Counter(y).most_common()}")

    clf = GradientBoostingClassifier(n_estimators=150, max_depth=4, random_state=42)
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    y_pred = cross_val_predict(clf, X, y, cv=cv)

    print(f"\n5-Fold CV Accuracy: {accuracy_score(y, y_pred):.1%}")
    print(f"\n{classification_report(y, y_pred, zero_division=0)}")

    clf.fit(X, y)

    importances = sorted(zip(FEATURE_NAMES, clf.feature_importances_), key=lambda x: -x[1])
    print("Feature importances:")
    for name, imp in importances:
        bar = "#" * int(imp * 50)
        print(f"  {name:20s}  {imp:.3f}  {bar}")

    # Save metadata
    meta = {
        "accuracy_cv5": round(accuracy_score(y, y_pred), 3),
        "n_profiles": len(labeled),
        "feature_importances": [(n, round(float(v), 4)) for n, v in importances],
        "levels": ["junior", "mid", "senior", "head", "exec"],
    }
    Path(__file__).parent.joinpath("out", "seniority_model_meta.json").write_text(
        json.dumps(meta, indent=2), encoding="utf-8"
    )
    print(f"\nSaved metadata.")


if __name__ == "__main__":
    main()
