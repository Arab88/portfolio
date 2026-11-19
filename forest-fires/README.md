# Can weather predict how big a forest fire gets?

Notebook: [forest_fires.ipynb](forest_fires.ipynb)

## Question

Fire fighters would like to know in advance which fires will grow large. Can the weather and
the dryness of the forest on the day of a fire predict how much area it burns, or at least
whether it becomes a large fire?

## Data

- **Source:** [Forest Fires](https://archive.ics.uci.edu/dataset/162/forest+fires),
  UCI Machine Learning Repository (Cortez and Morais, 2007): fires recorded in the
  Montesinho natural park in north-east Portugal. The file is in
  [data/](data/forestfires.csv).
- **One row** is one fire.
- **Size:** 517 rows, 12 attributes and the burned area in hectares. The attributes are the
  location in the park (a 9 by 9 grid), month, weekday, four dryness indices of the Canadian
  Fire Weather Index system, temperature, humidity, wind and rain. No values are missing.

## Method

The burned area is described first. Then linear regression and a random forest are compared
with the simple guess "always the average", predicting the area on a logarithmic scale; and
logistic regression and a random forest try to tell fires of at least 10 hectares from
smaller ones. Every score comes from 5-fold cross-validation repeated 10 times, so each
fire is predicted by models that never saw it.

## Main result

A few fires burn most of the forest: the 5 largest of 517 fires burned 38 % of the total
area, and 48 % of the fires burned nothing measurable. On unseen fires no model beat the
simplest guess, and none could tell large fires from small ones (ROC AUC about 0.5, a coin
flip).

![Share of the burned area by share of fires](key_plot.png)

*Fires ranked from the largest; the curve shows how much of the total burned area the
largest fires account for.*

## What I learned

A negative result is still a result, and it is worth reporting honestly: a more complex
model would not have helped, because the information needed is not in the table. I also
learned to check what a model is compared against. R squared on this data is near zero or
negative for every model, which looks like a failure until you see that a handful of fires
decide the total.

## Limits

- Only fires that happened are recorded, so the data cannot say which days are dangerous.
- 517 rows, and the burned area is dominated by a few fires.
- There is no day of the month, so fires cannot be put in time order.
- Missing from the table: how fast the fire was reached and fought, the vegetation, the
  terrain.

## How to run

```
pip install -r ../requirements.txt
jupyter nbconvert --to notebook --execute forest_fires.ipynb
```
