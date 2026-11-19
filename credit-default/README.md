# Where should a bank draw the line? Credit card defaults in Taiwan

Notebook: [credit_default.ipynb](credit_default.ipynb)

## Question

A bank wants to refuse credit to clients who are likely to miss their payments. Where should
it set the cutoff on the predicted risk if missing a defaulter costs several times more than
refusing a good client? And does a higher credit limit really protect against default, or
does it only reflect who the bank already trusts?

## Data

- **Source:** [Default of Credit Card Clients](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients),
  UCI Machine Learning Repository (Yeh and Lien, 2009): clients of a Taiwanese bank in 2005.
  The file is in [data/](data/credit_default_raw.csv).
- **One row** is one client.
- **Size:** 30,000 rows, 23 attributes and the outcome "defaulted on the next month's
  payment" (22.1 % did). The attributes are the credit limit, sex, education, marital status,
  age, the repayment status of each of the last six months, and the bill and payment amounts
  of each of those months. No values are missing.

## Method

Five logistic regressions (`statsmodels`), each adding information, show how the credit limit
relates to default. Then logistic regression and gradient boosting (`scikit-learn`) are
compared on a held-out test set (60 % training, 20 % validation, 20 % test). The better
model is used to find, for three assumed cost ratios, the cutoff with the lowest expected
cost. The cutoff is chosen on the validation part and its cost measured on the test part.

## Main result

The usual cutoff of 0.5 is a choice, not a neutral default. The best cutoff falls as a missed
defaulter gets more costly: 0.28, 0.15 and 0.09 when a missed defaulter costs 2, 5 and 10
times a wrongly refused good client. With a ratio of 5, the chosen cutoff lowers the expected
cost by about a quarter compared with 0.5 (74.5 to 55.4 per 100 clients), while the 0.5 cutoff
finds only 36 % of the defaulters.

![Expected cost against the cutoff](key_plot.png)

*Expected cost per 100 clients on the test set for three assumed cost ratios; the dots mark
the cutoff chosen on the validation set.*

Two other findings:

- Accuracy hides the problem: at 0.5 the model is 82.2 % accurate, but approving everyone
  already gives 77.9 %.
- A high credit limit mostly marks clients who already pay on time. The odds of default are
  28 % lower per extra NT$100,000 of limit when nothing else is known, but only 7 % lower
  once payment history, bills and payments are taken into account.

Gradient boosting separates defaulters better than logistic regression (ROC AUC 0.785
against 0.728 on the test set).

## What I learned

A model score is not the end of the work: the decision rule on top of it depends on what
mistakes cost, and that is a business assumption that should be stated and varied, not hidden
in a default of 0.5. I also learned how easily a correlation turns out to be a stand-in for
something else once the right variable is added.

## Limits

- The cost ratios 2, 5 and 10 are assumptions, not facts about this bank.
- One bank, one year (2005), and every client is treated alike whatever the amount lent.
- The cutoff is chosen on one validation split, so it is a little noisy.
- The repayment status is treated as a number, which assumes each extra month of delay
  matters equally.
- Using sex to decide on credit is restricted in many countries; a real system would need a
  separate fairness check.

My instructor provided this dataset for a group course project on logistic regression of
the credit limit. This portfolio analysis is a separate extension that compares prediction
models and decision thresholds under different assumed costs of mistakes.

## How to run

```
pip install -r ../requirements.txt
jupyter nbconvert --to notebook --execute credit_default.ipynb
```
