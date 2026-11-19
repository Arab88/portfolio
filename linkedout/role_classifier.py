"""
Step 3: Role classifier — predict role from skills.
Run: python model/role_classifier.py

Uses profiles_labeled.json, trains a Random Forest on skill vectors.
"""
import json
import sys
import io
from pathlib import Path
from collections import Counter

if sys.stdout.encoding != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

SRC = Path(__file__).parent / "out" / "profiles_labeled.json"


def build_skill_vocab(profiles, min_count=5):
    counts = Counter()
    for p in profiles:
        for s in p.get("skills", []):
            counts[s] += 1
    return sorted(s for s, c in counts.items() if c >= min_count)


def skill_vector(skills_list, vocab_index):
    vec = [0] * len(vocab_index)
    for s in skills_list:
        if s in vocab_index:
            vec[vocab_index[s]] = 1
    return vec


def extra_features(p):
    return [
        len(p.get("skills", [])),
        len(p.get("experience", [])),
        len(p.get("education", [])),
        p.get("total_exp_months", 0),
        p.get("max_level", -1),
        p.get("certifications_count", 0),
        p.get("publications_count", 0),
        p.get("volunteer_count", 0),
        len(p.get("about", "")),
        1 if p.get("premium") else 0,
        p.get("headline", "").count("|"),
    ]


def main():
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.model_selection import cross_val_predict, StratifiedKFold
    from sklearn.metrics import classification_report, accuracy_score

    raw = json.loads(SRC.read_text(encoding="utf-8"))
    labeled = [p for p in raw if p.get("role", "unknown") != "unknown"]
    print(f"Labeled profiles: {len(labeled)}")

    vocab = build_skill_vocab(labeled, min_count=5)
    vocab_idx = {s: i for i, s in enumerate(vocab)}
    print(f"Skill features: {len(vocab)}")

    X = [skill_vector(p["skills"], vocab_idx) + extra_features(p) for p in labeled]
    y = [p["role"] for p in labeled]

    clf = RandomForestClassifier(n_estimators=200, max_depth=20, random_state=42, class_weight="balanced")

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    y_pred = cross_val_predict(clf, X, y, cv=cv)

    print(f"\n5-Fold Cross-Validation Accuracy: {accuracy_score(y, y_pred):.1%}")
    print(f"\n{classification_report(y, y_pred, zero_division=0)}")

    clf.fit(X, y)

    importances = sorted(zip(vocab, clf.feature_importances_), key=lambda x: -x[1])
    print("Top 20 most important skills:")
    for skill, imp in importances[:20]:
        print(f"  {imp:.4f}  {skill}")

    # Predict unknowns
    unknowns = [p for p in raw if p.get("role", "unknown") == "unknown"]
    if unknowns:
        X_unk = [skill_vector(p["skills"], vocab_idx) + extra_features(p) for p in unknowns]
        preds = clf.predict(X_unk)
        pred_dist = Counter(preds)
        print(f"\nPredicted roles for {len(unknowns)} unknown profiles:")
        for role, cnt in pred_dist.most_common():
            print(f"  {cnt:4d}  {role}")

        for p, pred in zip(unknowns, preds):
            p["role_predicted"] = pred

    # Save model metadata
    meta = {
        "vocab": vocab,
        "accuracy_cv5": round(accuracy_score(y, y_pred), 3),
        "n_labeled": len(labeled),
        "n_predicted": len(unknowns),
        "top_features": [(s, round(float(v), 4)) for s, v in importances[:30]],
    }
    Path(__file__).parent.joinpath("out", "role_model_meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # Save full dataset with predictions
    OUT = Path(__file__).parent / "out" / "profiles_final.json"
    OUT.write_text(json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved: {OUT}")


if __name__ == "__main__":
    main()
