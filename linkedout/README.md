# Can a list of skills tell what someone does?

Code: [role_labels.py](role_labels.py), [role_classifier.py](role_classifier.py),
[seniority_predictor.py](seniority_predictor.py), [skill_recommender.py](skill_recommender.py),
[career_path.py](career_path.py) · Test: [test_role_labels.py](test_role_labels.py)

## Question

Looking only at the skills a person lists on a professional profile, can a model tell their
role (frontend developer, data scientist, recruiter and so on)? And is seniority better read
from skills or from work history?

## Data

- **Source:** public professional profiles that I collected myself in November 2026, mostly
  people from the IT community of Kazakhstan.
- **One row** is one profile.
- **Size:** 1,279 profiles. Main fields: headline, list of skills, work history (title,
  company, dates), education, languages, and counts of certificates and projects.
- **The data are not shared.** Even without names, the combination of company and job title
  is unique for almost every profile, so a published table would let anyone find the real
  person. This folder contains the code and the results only.
- The sample is not representative: many students of one university and many people found
  through searches about AI.

## Method

1. **Labels.** The role comes from keywords in the headline ("Frontend Developer",
   "Recruiter", "Mechanical Engineer") with hand-written rules: 18 roles, 899 profiles labelled
   (70 %). The rules are checked by a small test.
2. **Role from skills.** A random forest on 0/1 skill indicators (459 skills that appear at
   least 5 times) plus a few counts. A random forest handles many sparse features and
   interactions without tuning. Accuracy is measured with 5-fold cross-validation.
3. **Seniority from history.** Gradient boosting on numeric features: months of experience,
   number of positions, growth in job level, profile size. Seniority comes from the job titles.
4. **Skill suggestions.** For each skill, how often other skills appear next to it; plus the
   skills most common in the person's role.

## Main result

Skills alone place a person in the right one of 18 roles **48 %** of the time, against 15 %
for always guessing the most common role. Roles with distinctive tools are recognised well
(recruiter 71 %, frontend 69 %, designer 67 %, QA 63 % of cases), while a generic
"software engineer" is confused with almost everything (16 %). Seniority is predicted
correctly **63.5 %** of the time (5 levels, 33 % by guessing), and the two strongest features
are months of experience and growth in job level, not skills.

![Confusion matrix of the role classifier](key_plot.png)

*Each row is the true role, each column the predicted role; a cell shows the share of the
row. A strong diagonal means the role is recognised.*

## What I learned

Most of the work was in the labels, not the model: the rule "engineer means software
engineer" put mechanical and mining engineers into the software class, and fixing the rules
helped more than tuning. I also learned that removing names does not make personal data
anonymous, which is why the table is not published.

## Limits

- Labels come from headlines and are noisy; some people list several roles.
- Many profiles show only part of their skills.
- The results describe this sample, not the labour market of Kazakhstan.
