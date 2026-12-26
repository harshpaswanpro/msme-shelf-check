# Shelf Check: one jar, or the whole shelf?

> **Is one product to blame, or the whole shop?** Usually the whole shop: 102 of 150 falling shops lost sales across their products.

**A small shop's sales fell by half. Is one product to blame, or is everything selling less?** The answer decides what you do on Monday. This project checks it on real shops, then turns it into a review a consultant can use with a client every week.

**[Find the jar to blame](https://harshpaswanpro.github.io/msme-shelf-check/)** (works on a phone too)

![Tour of the page: jars empty over six months, then you pick the one to blame](assets/tour.gif)

## The short version

- **Usually it is the whole shelf.** Of 150 shops whose sales fell by 20% or more and that kept trading, 102 lost sales across their products. Only 48 could blame one product.
- **The drop is about customers, not prices.** In the typical shop, fewer orders explain 97% of the fall. Smaller orders explain the rest.
- **To choose who to visit, watch total sales.** Visiting the clients whose total fell most was right 74% of the time. Watching only the best seller was right 40% of the time. A client picked at random was in trouble 33% of the time.

![Two charts: the shape of the drop, and how often a visit was needed](assets/findings.png)

| One visit for every ten clients, 292 visits | Visits that were needed | Likely range |
|---|---:|---:|
| Total sales fell most | 74% | 68% to 80% |
| Most products stopped selling | 55% | 48% to 62% |
| Best seller fell most | 40% | 32% to 48% |

A visit was "needed" when the shop then sold half its usual amount or less over the next eight weeks.

## What you do on the page

1. **Look.** Eight glass jars stand on a shop shelf. Each is one product, and the fuller it is, the more it sells.
2. **Watch.** Six months go by and the jars empty. Red threads mark where each one started.
3. **Decide.** Tap the jar to blame, or say it is the whole shelf.
4. **Compare.** Ten more jars show how often each answer is right.
5. **Plan.** A clipboard shows the review for one client, with three next steps.

The four shops are real and their names are removed. What fills each jar (chickpeas, almonds, sweets) is decoration, because the data does not say what was sold. Everything is drawn live in the browser with no 3D library, photo or downloaded model. When the view is still, the page averages up to 72 slightly different pictures, which gives the soft shadows and clean glass.

## Use it on a client

The client's sales go in a CSV file with four columns: `date`, `order`, `product`, `amount`.

```
shelfcheck review client.csv --excel review.xlsx
```

```
Sales are down 26%: 6,869 before, 5,050 now.
One product explains most of the drop.
Item 2 lost most: 89% of the drop. Orders went from 117 to 82.

Next steps:
1. Check whether Item 2 is out of stock, priced above rivals or badly shown (Consultant, by 2018-08-23). Measure: Cause written down.
2. Fix that one cause for Item 2 (Owner, by 2018-08-28). Measure: Weekly sales of Item 2.
3. Choose a second product to grow, so one product is not the whole business (Owner and consultant, by 2018-09-11). Measure: Share of sales from the best seller.
```

The review counts back from the last sale. If a client has gone quiet, add `--until` with today's date.

[reports/client_review.xlsx](reports/client_review.xlsx) gives the same finding with live formulas. It also has a weekly trend and an action tracker that turns late steps red.

| Command | What it does |
|---|---|
| `shelfcheck review` | One client: what changed, the likely cause and dated next steps |
| `shelfcheck visits --on 2018-07-02` | Which clients to visit first |
| `shelfcheck study` | Runs both tests again |
| `shelfcheck report` | Rebuilds the results, chart, workbook and page |

The limits and the standard steps for each finding are in [config.yml](config.yml).

## Run it

```
pip install -e ".[dev]"
shelfcheck review
pytest -q
```

## How the tests work

**Shape of the drop.** I compared the last 182 days with the 182 before them, for 267 shops with at least 30 orders and 5 products in the first half. 157 fell by 20% or more, and 7 of those stopped selling. One product is "to blame" when it explains at least half of the shop's drop.

**Who to visit.** Every four weeks, each rule looks at the last four weeks against the twelve before them and picks one client in ten. A test fails if anything from later dates can leak in. The likely range comes from redrawing whole shops 1,000 times.

**Does the headline depend on my limits?** The size does, the direction does not. If one product is to blame from 40% of the drop, the share of one-product shops is 40%. From 60% it is 24%. With three-month halves instead of six, it is 41%.

## What this cannot tell you

- These are **online sellers in Brazil in 2017 and 2018**, on one marketplace. Indian small businesses may behave differently, so run it on your own clients first.
- It finds where sales were lost, **not why**. A product may have been out of stock, too expensive or just out of season.
- In 80% of the drops the biggest loser was also the old best seller. Part of that is luck, because the best seller has the most to lose.
- Nobody visited these shops. The test shows who to visit, not how much a visit helps.
- The next steps are my suggestions and have not been tested.

## Data

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), CC BY-NC-SA 4.0. See [data/README.md](data/README.md) for what I kept and changed.

This is an independent student project, built with AI assistance. It is not connected with Olist or any other company.

**[See all my projects](https://harshpaswanpro.github.io/)** in one room.
