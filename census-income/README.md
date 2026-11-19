# Who does an income model get wrong?

Notebook: [census_income.ipynb](census_income.ipynb)

## Question

Can a person's demographic and work attributes predict whether they earn more than
50,000 USD a year, and does the model make the same kinds of mistakes for men and for women?

## Data

- **Source:** [UCI Adult / Census Income](https://www.openml.org/d/1590) (OpenML `adult`,
  version 2), taken from the 1994 US census. The notebook downloads it, no file is needed.
- **One row** is one person.
- **Size:** 48,842 rows, 14 attributes plus the income label. 12 attributes are used: the
  census sampling weight and a duplicate education column are dropped.
- 24 % of people earn more than 50K, so the two classes are imbalanced.

## Method

The data are split into 70 % training, 15 % validation and 15 % test, keeping the same share
of high earners in each part. All preprocessing is fitted on the training part only.

A baseline that always answers "50K or less" is compared with five models of rising
complexity: a shallow decision tree, logistic regression, gradient boosting, a full decision
tree and a random forest. Gradient boosting was best on the validation part, so it was tuned
and its decision threshold was chosen there. The test part was used once, at the end.

Accuracy alone is misleading here: the baseline is 76 % accurate without finding a single
high earner. The models are therefore compared by precision (how many flagged people really
are high earners) and recall (how many high earners are found).

## Main result

On the test set the final model is 87.0 % accurate, finds 70.7 % of high earners, and 73.8 %
of the people it flags really are high earners.

It finds high-earning women and men almost equally often (67.1 % and 71.4 %; the difference
of 4.3 points has a 95 % interval from -1.3 to +9.9, so it may be zero). But it wrongly
flags 11.2 % of lower-earning men as high earners against 2.5 % of lower-earning women, a
gap of 8.7 points (95 % interval 7.5 to 9.9).

![Error rates of the final model by sex](key_plot.png)

*Left: share of real high earners the model finds. Right: share of people earning 50K or
less that the model wrongly flags as high earners. Bars show 95 % bootstrap intervals.*

## What I learned

One overall score can hide very different behaviour for different groups, so I now check
error rates per group and put an interval on every gap before calling it real. The model
learned the 1994 pay gap from the data (31 % of men and 11 % of women in the training part
earn more than 50K); it measures that gap, it does not explain what causes it.

## Limits

- One fixed split; the gain from tuning (about +0.01 in F1 score) is within the noise.
- The fairness gap is measured, not corrected.
- Predicted probabilities are not calibrated.
- The data are from 1994 and describe the US only.

## How to run

```
pip install -r ../requirements.txt
jupyter nbconvert --to notebook --execute census_income.ipynb
```

Takes a few minutes and needs an internet connection for the first download.
