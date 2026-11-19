# Does a bigger bill buy a better café?

Notebook: [cafes_almaty.ipynb](cafes_almaty.ipynb) · Scraper: [scraper.py](scraper.py)

## Question

In Almaty, do more expensive cafés and restaurants get higher ratings from their visitors,
and does the answer change once we account for how popular a place is and where it is?

## Data

- **Source:** public listings on [2GIS](https://2gis.kz/almaty), the main city directory in
  Kazakhstan, search query "кафе" (café) in Almaty. I collected them myself on
  17 November 2026 with `scraper.py`.
- **One row** is one café, restaurant or bar.
- **Size:** 2,303 rows and 18 columns: name, type, address, district, coordinates, rating
  (1 to 5 stars), number of ratings, number of written reviews, average bill per person in
  tenge (KZT), number of branches, number of photos, categories, feature tags, date added.
- The average bill is missing for 18 % of places and the district for 17 %.
- The analysis uses the 2,102 places with at least 20 ratings; 1,771 of them show a bill.
- The saved counters sum to 1,408,652 written reviews and 2,602,490 ratings. These are
  listing counters, not downloaded review texts or a verified count of unique reviews.
  There is no review-text dataset yet, so sentiment or topic analysis requires another
  collection step.

## Method

First the mean rating is compared across five price groups of equal size. Then a linear
regression (ordinary least squares, `statsmodels`) relates the rating to the bill, the
number of ratings and the district. The regression is needed because expensive places are
also more popular and more central: it shows the link with price while the other two are
held fixed. Standard errors are robust to unequal noise between places.

## Main result

More expensive places are rated higher, but only a little. The cheapest fifth averages
4.62 stars and the most expensive fifth 4.80. Once popularity and district are held fixed,
doubling the bill goes with about +0.05 star (95 % interval 0.03 to 0.07), while ten times
more ratings go with about +0.12 star. Bill, popularity and district together explain only
12 % of the differences in rating.

![Mean rating by price group](key_plot.png)

*Points are group means, bars are 95 % confidence intervals, n is the number of places.*

Other findings: the south and centre of the city are more expensive and better rated than
the north (partly because northern places have far fewer ratings), and chains are rated the
same as single places.

## What I learned

A relationship can be statistically clear and still small: with 88 % of the ratings between
4.5 and 5.0, the honest answer is "yes, slightly". I also learned to check who is missing from
the data: places that hide their bill are less popular, so the result describes places that
publish one.

## Limits

- An association, not a cause: good places can afford to charge more.
- Ratings may be inflated by fake reviews.
- One search query on one day: closed places are absent, and the search order is partly
  shaped by advertising.

## How to run

```
pip install -r ../requirements.txt
jupyter nbconvert --to notebook --execute cafes_almaty.ipynb
```

To collect the data again (opens a Chrome window, takes about 35 minutes):

```
pip install -r requirements.txt
python scraper.py
python test_scraper.py
```

The scraper reads only public listing pages, waits 2 to 4 seconds between pages and, if the
site shows a captcha, waits for a person to solve it.
An unloaded page raises a timeout and is retried up to three times. An explicitly loaded
empty result ends collection. This distinction prevents a loading failure from silently
looking like the end of the search.
