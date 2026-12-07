# Insurance Customer and Product Analytics

An exploratory investigation of insurance records covering product mix, regional distributions, customer age bands, profession and recorded contract values. The maintained book extraction project is [Automated Book Data Extraction](https://github.com/LeonardLeo/Automated-Book-Data-Extraction).

## Methodology

The analysis validates record identifiers, standardises a known profession spelling, parses contract sums expressed as ordinary numbers or thousands with a K suffix, and checks closing-month values. Missing observations are retained rather than assigning a fictitious product or profession. Each statistical comparison uses eligible records only.

Product and profession, and product and region, are examined using chi-square tests with Cramér's V effect sizes and expected-count diagnostics. Contract values are compared with Kruskal–Wallis tests and rank-based effect sizes; Holm adjustment covers the four prespecified tests. These are associations in the observed records, not causal estimates or evidence of customer-level purchasing behaviour. The amount currency is not established, so results use source units.

## Reproduce

```bash
pip install -r requirements-analysis.txt
python -m unittest -v test_insurance_analysis
python insurance_analysis.py
```

The outputs include aggregate product summaries, age and regional product counts, three charts and a statistical report. Count cells below ten are suppressed in the exported cross-tabulations. No row-level records or identifiers are exported by this implementation. This does not establish anonymity or redistribution permission for the source data.

## Verified analytical findings

The [validated run](https://github.com/LeonardLeo/Applied-Data-Analysis-and-Web-Scraping/actions/runs/47788544785) processed 14,845 distinct record IDs and passed three tests. The source has 11 missing products, 18 missing professions, 10 missing ages and 13 missing contract values. All nonmissing amounts and closing dates parsed successfully.

| Product | Records | Median contract sum (source units) |
| --- | ---: | ---: |
| Life | 6,882 | 20,000 |
| Health | 3,599 | 33,000 |
| Car | 3,213 | 20,000 |
| Household | 1,140 | 20,000 |

| Comparison | Effect size | Holm-adjusted p-value |
| --- | ---: | ---: |
| Product vs profession (Cramér's V) | 0.158 | 6.44 × 10⁻²²⁰ |
| Product vs region (Cramér's V) | 0.025 | 0.00539 |
| Contract sum by product (epsilon squared) | 0.092 | 3.98 × 10⁻²⁹⁶ |
| Contract sum by profession (epsilon squared) | 0.041 | 1.07 × 10⁻¹²⁶ |

The region comparison illustrates the distinction between statistical significance and practical importance: its effect size is very small. Three expected cells in the profession comparison and four in the region comparison are below five; interpret the asymptotic p-values with that caveat. Record IDs are unique, but the source does not establish independence at customer level. The observed first-rate-paid field is a recorded status, not a measure of customer retention.

## Generated figures

![product mix](docs/figures/product_mix.jpg)

![age product](docs/figures/age_product.jpg)

![median amount](docs/figures/median_amount.jpg)
