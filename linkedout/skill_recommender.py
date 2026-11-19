"""
Step 4: Skill recommender — suggest missing skills based on role + existing skills.
Run: python model/skill_recommender.py

Two methods:
1. Co-occurrence: "people with skill A also have skill B"
2. Role-gap: "frontend devs usually have X, you're missing it"
"""
import json
import sys
import io
from pathlib import Path
from collections import Counter, defaultdict

SRC = Path(__file__).parent / "out" / "profiles_labeled.json"
OUT = Path(__file__).parent / "out" / "skill_recommender_data.json"


def build_cooccurrence(profiles, min_count=10):
    pair_count = defaultdict(int)
    skill_count = Counter()
    for p in profiles:
        skills = list(set(p.get("skills", [])))
        for s in skills:
            skill_count[s] += 1
        for i, a in enumerate(skills):
            for b in skills[i+1:]:
                pair_count[(a, b)] += 1
                pair_count[(b, a)] += 1

    conditional = {}
    for (a, b), cnt in pair_count.items():
        if skill_count[a] >= min_count:
            prob = cnt / skill_count[a]
            if prob >= 0.3:
                conditional.setdefault(a, []).append((b, round(prob, 2), cnt))

    for k in conditional:
        conditional[k].sort(key=lambda x: -x[1])
        conditional[k] = conditional[k][:10]

    return conditional, skill_count


def build_role_skills(profiles, min_pct=0.25):
    role_skills = defaultdict(Counter)
    role_count = Counter()
    for p in profiles:
        role = p.get("role", "unknown")
        if role == "unknown":
            continue
        role_count[role] += 1
        for s in p.get("skills", []):
            role_skills[role][s] += 1

    role_top = {}
    for role, counts in role_skills.items():
        n = role_count[role]
        top = [(s, round(c / n, 2)) for s, c in counts.most_common(50) if c / n >= min_pct]
        role_top[role] = top

    return role_top, role_count


def recommend_for_profile(profile, role_top, cooccurrence, n=7):
    current = set(profile.get("skills", []))
    role = profile.get("role", "unknown")
    scores = Counter()
    reasons = {}

    if role in role_top:
        role_skills_set = {s for s, _ in role_top[role]}
        for skill, pct in role_top[role]:
            if skill not in current:
                scores[skill] += pct * 2
                reasons[skill] = ("role", pct)

    for s in current:
        if s in cooccurrence:
            for related, prob, _ in cooccurrence[s]:
                if related not in current:
                    scores[related] += prob
                    if related not in reasons or reasons[related][1] < prob:
                        reasons[related] = ("cooccur", prob, s)

    recs = []
    for skill, score in scores.most_common(n):
        r = reasons.get(skill)
        if r and r[0] == "role":
            why = f"{int(r[1]*100)}% of {role} specialists have it"
        elif r and r[0] == "cooccur":
            why = f"pairs well with {r[2]} ({int(r[1]*100)}% overlap)"
        else:
            why = "commonly found in similar profiles"
        recs.append({"skill": skill, "score": round(score, 2), "reason": why})
    return recs


def format_profile_card(profile, role_top, cooccurrence):
    current = profile.get("skills", [])
    role = profile.get("role", "unknown")
    lines = [f"  Профиль {profile.get('id', '?')} · {role}", ""]

    # You know — highlight strengths matching the role
    matched = []
    if role in role_top:
        role_set = {s for s, _ in role_top[role]}
        matched = [s for s in current if s in role_set]
    if matched:
        lines.append(f"  You know ({len(current)} skills, {len(matched)} match your role):")
        for s in matched[:8]:
            lines.append(f"    + {s}")
        if len(matched) > 8:
            lines.append(f"    ... and {len(matched)-8} more")
    else:
        lines.append(f"  You know: {len(current)} skills")

    # Learn next
    recs = recommend_for_profile(profile, role_top, cooccurrence)
    if recs:
        lines.append(f"\n  Learn next:")
        for r in recs[:5]:
            lines.append(f"    > {r['skill']}  — {r['reason']}")

    return "\n".join(lines)


def main():
    raw = json.loads(SRC.read_text(encoding="utf-8"))
    print(f"Profiles: {len(raw)}")

    cooccurrence, skill_count = build_cooccurrence(raw)
    role_top, role_count = build_role_skills(raw)

    print(f"\nSkills with co-occurrence data: {len(cooccurrence)}")
    print(f"Roles with skill profiles: {len(role_top)}")

    print(f"\n{'='*60}")
    print("ROLE SKILL PROFILES (top skills per role)")
    print(f"{'='*60}")
    for role in sorted(role_top):
        top5 = role_top[role][:8]
        skills_str = ", ".join(f"{s} ({int(p*100)}%)" for s, p in top5)
        print(f"  {role:16s} [{role_count[role]:3d}]: {skills_str}")

    print(f"\n{'='*60}")
    print("CO-OCCURRENCE EXAMPLES")
    print(f"{'='*60}")
    examples = ["React", "Docker", "Python", "Figma", "Recruiting", "Apache Airflow"]
    for skill in examples:
        if skill in cooccurrence:
            top3 = cooccurrence[skill][:5]
            pairs = ", ".join(f"{s} ({int(p*100)}%)" for s, p, _ in top3)
            print(f"  {skill:20s} → {pairs}")

    print(f"\n{'='*60}")
    print("SAMPLE RECOMMENDATIONS")
    print(f"{'='*60}")
    samples = [p for p in raw if p.get("role") != "unknown" and len(p.get("skills", [])) >= 5][:5]
    for p in samples:
        print(f"\n{'─'*50}")
        print(format_profile_card(p, role_top, cooccurrence))

    # Save data
    output = {
        "role_profiles": {r: [(s, p) for s, p in skills] for r, skills in role_top.items()},
        "top_cooccurrences": {s: pairs[:5] for s, pairs in cooccurrence.items() if skill_count[s] >= 20},
        "role_counts": dict(role_count.most_common()),
    }
    OUT.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nSaved: {OUT}")


if __name__ == "__main__":
    if sys.stdout.encoding != "utf-8":
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    main()
