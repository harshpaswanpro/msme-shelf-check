# Data

Both files are cut down from the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). They, and anything made from them, keep that licence.

## sales.csv.gz

99,429 sales lines from 886 shops, 2 January 2017 to 26 August 2018.

| Column | Meaning |
|---|---|
| `shop`, `order`, `product` | New numbers that replace the original ids |
| `date` | Day the customer ordered |
| `amount` | Price of the item in Brazilian reais, without delivery |

Changes from the original: cancelled and unavailable orders are left out, and so are shops with fewer than 20 sales lines. No customer, place or product name is kept.

To rebuild it, download the dataset and run:

```
shelfcheck prepare olist_order_items_dataset.csv olist_orders_dataset.csv
```

## sample_client.csv

One of those shops, with its last year of sales, in the layout a client's own file should have. Orders and products are renumbered again as "Bill 1" and "Item 1".
