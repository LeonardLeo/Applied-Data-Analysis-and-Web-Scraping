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
