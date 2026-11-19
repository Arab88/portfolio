# Specifications or brand: what sets the price of a smartphone on Ozon.kz?

Notebook: [phone_prices.ipynb](phone_prices.ipynb) · Data preparation: [prepare_data.py](prepare_data.py)

## Question

Does a phone that claims more memory and storage cost more, and how much of the price is
explained by the brand name instead?

## Data

- **Source:** smartphone listings on [Ozon.kz](https://www.ozon.kz), a large online
  marketplace in Kazakhstan. I scraped this snapshot myself on 21 to 25 April 2026.
- **One row** is one listing with a real price.
- **Size:** 4,095 rows and 9 columns: price in tenge (KZT), brand, refurbished or new,
  regional version, and the specifications as claimed by the seller: memory (RAM), storage,
  main camera, battery, screen size. See [data/phones.csv](data/phones.csv).
- Product titles, links and seller names are removed. The raw scrape is not shared;
  `prepare_data.py` shows how the table is built from it.
- A listing has **no brand** when its title starts with the word "Смартфон" (smartphone)
  instead of a registered brand. That is 49 % of the listings.

## Method

First the median price is compared across claimed storage sizes, separately for branded and
no-brand phones. Then linear regressions of the logarithm of price (ordinary least squares,
`statsmodels`) measure how much of the price differences the claimed memory and storage
explain, without and with the brand. The logarithm turns coefficients into percentage
differences, which suits prices that range from 5,000 to over 1,000,000 KZT.

## Main result

Across all listings, claimed memory and storage explain under 2 % of the variation in
log price; adding brand and refurbished status raises that to 69 %. For branded phones the median price climbs from
about 44,000 KZT at 64 GB to about 571,000 KZT at 1,024 GB. For no-brand phones it stays
between 37,000 and 56,000 KZT whatever storage the listing claims, and 82 % of them claim at
least 12 GB of memory and 512 GB of storage.

![Median price by claimed storage, branded and no-brand phones](key_plot.png)

*Median price of new phones by the storage claimed in the listing; n is the number of
listings behind each point.*

Among branded phones the specifications behave as expected: twice the memory goes with about
twice the price.

## What I learned

Before modelling, look at who is in the data: half of my "smartphone market" was a different
kind of product, and a single model over all rows would have hidden that. I also learned to
separate what the data show from what they cannot: the price does not follow the claimed
specification, but nothing here proves a claim is false.

## Limits

- Brand is decided from the listing title, so a branded phone listed without its brand would
  be misclassified.
- The brand comparison holds only memory and storage fixed, not the processor or screen.
- One snapshot from April 2026; 36 % of the scraped listings had no price and are left out.
- The original collection notebook is not included. The code here prepares and analyses
  the April 2026 snapshot; it does not recollect it.

## How to run

```
pip install -r ../requirements.txt
jupyter nbconvert --to notebook --execute phone_prices.ipynb
```
