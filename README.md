# Scripting for Data Analysis – Coursework 1

Two exercises from the MSc Applied Data Science programme at the University of Buckingham (2024): cleaning and analysing insurance records, and collecting structured book catalogue data from a practice website.

## Insurance product analysis

The first exercise starts with a supplied insurance CSV. The original solution examines missing values, incorrect data types, inconsistent contract sums and a misspelled profession category. It uses median and mode imputation, standardises dates and numeric fields, and constructs seven age groups. Subsequent analysis ranks product counts by region and profession and examines the relationship between products, professions and contract sums using contingency tables, chi-square tests and one-way ANOVA.

The [original Python solution](COURSE%20WORK%20-%201/coursework_1/section_solutions/section%201/section_1.py), [notebook](COURSE%20WORK%20-%201/coursework_1/section_solutions/notebooks/insurance_data_and_description_notebook.ipynb) and [coursework report](COURSE%20WORK%20-%201/Report.pdf) retain the submitted workflow and its outputs.

![Original age-group and product visualisation](COURSE%20WORK%20-%201/coursework_1/section_solutions/section%201/section_graph/Analyzing%20number%20of%20insurance%20products%20across%20different%20age%20groups.png)

## Book catalogue extraction

The second exercise uses Books to Scrape to collect book titles, prices, ratings, stock levels, categories and product identifiers. The historical CSV snapshots and original scraper are retained here. The maintained standalone implementation is [Automated Book Data Extraction](https://github.com/LeonardLeo/Automated-Book-Data-Extraction); there is no need to create another scraper from these same files.

## Reproducing the coursework

The original scripts expect their original relative working directories. The insurance script uses NumPy, pandas, Matplotlib, seaborn, scikit-learn and SciPy; some pandas APIs used in the original code have changed. The historical results are preserved, not represented as a fresh execution against current packages. A maintained insurance analysis would separate cleaning, statistical tests and report generation, and review data-sharing permissions before publishing records.

## Archive

The report, assignment brief, original archive, notebooks and screenshots are retained as academic work. The course brief and source material are not included in any independent software package.
