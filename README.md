# Insurance Customer and Product Analytics

Health insurance has the highest median contract sum in this dataset, but its first-payment flag is marked as paid less often than those of the other three products. Part of that difference becomes clearer when the dates of the contracts are taken into account.

This project examines 14,845 insurance records covering life, health, car and household products between July 1990 and December 1996.

## First-payment status

![Annual first-payment status by product and comparisons adjusted to a common closing-year mix](docs/figures/payment-review.jpg)

Across the six complete calendar years from 1991 to 1996, the proportion of records marked as paid falls for every product. Health contracts are especially concentrated towards the end of the period: 1,531 of the 3,381 health records in these years closed in 1996.

I used the pooled distribution of closing years as a common set of weights. Each product's annual paid shares are averaged using those weights, so the comparison does not depend solely on its own closing-year mix.

| Product | Records, 1991–96 | Unadjusted paid share | Year-standardised |
| --- | ---: | ---: | ---: |
| Life | 6,188 | 29.93% | 27.87% |
| Health | 3,381 | 15.79% | 23.76% |
| Car | 2,869 | 33.01% | 30.24% |
| Household | 947 | 50.37% | 44.00% |

Household still has the highest recorded paid share after standardisation. Health's share increases by eight percentage points, while the other three decrease.

The dataset does not say when payment status was observed or provide payment dates. More recent contracts may simply have had less time to be paid. The analysis therefore describes recorded first-payment status rather than payment speed, retention, default or the effect of changing insurance practices.

## Contract values and product mix

![Contract sum percentiles by product and product shares within age bands](docs/figures/contract-review.jpg)

| Product | Records | Median contract sum | Middle 50% |
| --- | ---: | ---: | ---: |
| Life | 6,882 | 20,000 | 15,000–30,000 |
| Health | 3,599 | 33,000 | 20,000–50,000 |
| Car | 3,213 | 20,000 | 14,000–30,000 |
| Household | 1,140 | 20,000 | 10,000–25,000 |

Health has both the largest median and the broadest 10th-to-90th-percentile range (10,000 to 82,000). Contract sums are reported in source units because the currency is not established. They are not premium revenue or profit.

The product composition also varies by age band. Health represents 52.49% of the known-product records among those aged 17–24, while life insurance represents 55.25% among those aged 40–49. The shares describe the historical records, not demand in the wider population. Age bands with a product count below ten are omitted from the composition chart.

## Statistical comparisons

I used chi-square tests for categorical associations and Kruskal–Wallis tests for differences in contract sum distributions. Holm adjustment covers these four comparisons.

| Comparison | Effect size | Adjusted p-value |
| --- | ---: | ---: |
| Product and profession (Cramér's V) | 0.158 | 6.44 × 10⁻²²⁰ |
| Product and region (Cramér's V) | 0.025 | 0.00539 |
| Contract sum by product (epsilon squared) | 0.092 | 3.98 × 10⁻²⁹⁶ |
| Contract sum by profession (epsilon squared) | 0.041 | 1.07 × 10⁻¹²⁶ |

The region comparison is statistically significant under the test assumptions, but its effect size is very small. Some expected counts are below five (three for profession and four for region), and unique record IDs do not establish customer-level independence. The tests should be interpreted with these limitations.

## Data and reproducibility

The supplied coursework dataset contains unique record IDs, product and region codes, profession, age, first-payment status, contract sum and closing month. Eleven records have no recorded product, 18 have no profession, ten have no age and 13 have no contract sum. All first-payment flags are recorded as Y or N. Missing values are retained rather than filled with invented categories or amounts.

Using Python 3.11:

```bash
python -m pip install -r requirements-analysis.txt
python -m unittest -v test_insurance_analysis
python insurance_analysis.py
```

| Output in `results/` | Contents |
| --- | --- |
| `payment_by_product.csv` | Counts and paid shares using known-status denominators |
| `payment_by_year_product.csv` | Annual counts, rates and common year weights |
| `payment_year_standardised.csv` | Unadjusted and standardised product shares |
| `contract_quantiles.csv` | Contract sum percentiles |
| `age_product_shares.csv` | Product composition within eligible age bands |
| `summary.json`, `contract_review.json` | Source checks, statistical tests and analytical results |
| `payment_review.png`, `contract_review.png` | Figures shown above |

The [numerical summary](docs/contract-review-summary.json) records the aggregate findings. The scripts do not export individual records or IDs. The existing coursework materials remain in `COURSE WORK - 1/`. The source's redistribution terms and customer-level independence have not been established.

The [book data extraction project](https://github.com/LeonardLeo/Automated-Book-Data-Extraction) covers the web scraping component separately.
