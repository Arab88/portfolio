# Bereket Kartbayev

Third-year Statistics and Data Science student at SDU University (School of Information
Technologies and Applied Mathematics) in Almaty, Kazakhstan. I collect my own data from the Kazakhstani
market, clean it, and use statistics and machine learning to answer one clear question at a
time. I am most interested in results that surprise me, including the ones that say
"the model does not help".

## Projects

| Project | What it answers | Methods |
|---|---|---|
| [Specifications or brand: smartphone prices on Ozon.kz](ozon-prices/) | Does a phone that claims more memory cost more? Across 4,095 listings, claimed memory and storage explain under 2 % of log-price variation; adding brand and refurbished status raises the explained share to 69 %. | Web scraping, regression on log price (statsmodels) |
| [Does a bigger bill buy a better café?](cafes-2gis/) | In 2,303 cafés of Almaty, more expensive places are rated higher, but doubling the bill goes with only +0.05 star. | Web scraping (Selenium), regression with robust errors, maps |
| [Who does an income model get wrong?](census-income/) | A model that is 87 % accurate wrongly flags 11.2 % of lower-earning men as high earners and 2.5 % of lower-earning women. | Model comparison, threshold tuning, fairness check with bootstrap intervals (scikit-learn) |
| [Where should a bank draw the line?](credit-default/) | With 30,000 credit card clients, the usual risk cutoff of 0.5 is rarely the cheapest: if a missed defaulter costs 5 times a refusal, it costs a third more than the best cutoff. | Logistic regression, gradient boosting, cost-based threshold |
| [Can weather predict how big a forest fire gets?](forest-fires/) | On 517 fires, the tested models did not beat "always guess the average" on log area; the 5 largest fires accounted for 38 % of total burned area. | Cross-validation, random forest, honest negative result |
| [Can a list of skills tell what someone does?](linkedout/) | On 1,279 professional profiles, skills alone pick the right one of 18 roles 48 % of the time (15 % by guessing); seniority follows experience, not skills. | Random forest, gradient boosting, rule-based labels with tests |

Each of the first five project folders has a short description (question, data, method, main
result, what I learned), a notebook that runs from top to bottom, and the data or the code
that collects it. The profile project shares code and results only: its data identify real
people.

The same page as a website: [arab88.github.io/portfolio](https://arab88.github.io/portfolio/). My main site, with hardware projects too: [arab88.vercel.app](https://arab88.vercel.app).

## Skills

- **Python:** pandas, NumPy, matplotlib, Jupyter
- **Statistics:** linear and logistic regression, confidence intervals, bootstrap (statsmodels, SciPy)
- **Machine learning:** model comparison, cross-validation, threshold tuning, fairness checks (scikit-learn)
- **Data collection:** web scraping with Selenium and requests, data cleaning
- **Software:** C++ for ESP32, FastAPI, React, Docker, Git, Linux

## Experience

**Intern, Alashed** · IoT payment system for self-service laundromats (August 2026 to present)

I take part in building a system where a customer pays by QR code and the payment starts a
washing machine through an ESP32 board:

- captured and studied the machine's serial traffic to understand its undocumented protocol;
- tested the firmware and the whole payment flow on real boards and machines;
- deployed the services to a Linux server with Docker;
- the web platform and the mobile app were built with AI coding tools; I set the requirements,
  checked and tested the result.

The code is private; I am happy to describe the architecture.

## Running the notebooks

Tested with Python 3.14, pandas 3.0, NumPy 2.5, SciPy 1.18, scikit-learn 1.9, statsmodels 0.15
and matplotlib 3.11.

```
pip install -r requirements.txt
cd credit-default
jupyter nbconvert --to notebook --execute credit_default.ipynb
```

Four notebooks read the files in their own `data/` folder and take under a minute each. The
census notebook downloads its data from OpenML, so it needs an internet connection and takes
a few minutes.

To check the saved notebooks and datasets from the portfolio root, then rerun every
notebook in a temporary copy:

```sh
python scripts/check_portfolio.py
python scripts/check_portfolio.py --execute
python cafes-2gis/test_scraper.py
```

The execution check leaves the source notebooks and plots untouched and writes a local
report to `.verification/report.json`. It uses the current Python environment and any
existing OpenML cache; it is not an isolated dependency-installation check.
Each executed notebook must also regenerate the key plot shown in its project README.

## Contact

- Email: [kartbaevbereket@gmail.com](mailto:kartbaevbereket@gmail.com)
- LinkedIn: [bereket-kartbayev](https://www.linkedin.com/in/bereket-kartbayev)
- GitHub: [Arab88](https://github.com/Arab88)
