# -*- coding: utf-8 -*-
"""
Working to clean and preprocess data from an Insurance company to allow the
for further analysis. Please refer to notebook for an even better breadown of 
the steps and processes for all questions answered.
"""
# Import Libraries
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.impute import SimpleImputer
from scipy.stats import chi2_contingency, f_oneway

# Create relevant functions
def eda(dataset: pd.DataFrame) -> dict:
    """
    Perform exploratory data analysis on the dataset.

    Parameters
    ----------
    dataset : pd.DataFrame
        Dataset to perform EDA.

    Returns
    -------
    dict
        A dictionary containing different evaluation metrics for exploring the 
        columns and understanding how values in the dataset are distributed.

    """
    data_unique = {}
    data_category_count = {}
    dataset.info()
    data_head = dataset.head()
    data_tail = dataset.tail()
    data_mode = dataset.mode().iloc[0]
    data_descriptive_stats = dataset.describe()
    data_more_descriptive_stats = dataset.describe(include = "all", datetime_is_numeric=True)
    data_correlation_matrix = dataset.corr(numeric_only = True)
    data_distinct_count = dataset.nunique()
    data_count_duplicates = dataset.duplicated().sum()
    data_count_null = dataset.isnull().sum()
    data_total_null = dataset.isnull().sum().sum()
    for each_column in dataset.columns:
        data_unique[each_column] = dataset[each_column].unique()
    for each_column in dataset.select_dtypes(object).columns:
        data_category_count[each_column] = dataset[each_column].value_counts()
    # Visuals
    dataset.hist(figsize = (15, 10), bins = 10)
    plt.figure(figsize = (15, 10))
    sns.heatmap(data_correlation_matrix, annot = True, cmap = 'coolwarm')
    plt.show()
    
    result = {"data_head": data_head,
              "data_tail": data_tail,
              "data_mode": data_mode,
              "data_descriptive_stats": data_descriptive_stats,
              "data_more_descriptive_stats": data_more_descriptive_stats,
              "data_correlation_matrix": data_correlation_matrix,
              "data_distinct_count": data_distinct_count,
              "data_count_duplicates": data_count_duplicates,
              "data_count_null": data_count_null,
              "data_total_null": data_total_null,
              "data_unique": data_unique,
              "data_category_count": data_category_count,
              }
    
    return result

def add_age_group(num: int) -> str:
    """
    This function bins the age column data into 7 sizes ranging from 
    AG-1 to AG-7, turning the numerical data column into a categorical feature
    that accounts for the different ages as a range of values.

    Parameters
    ----------
    num : int
        The numeric column to preform data binning on.

    Returns
    -------
    str
        The categorical data for each column based on the specified rules.

    """
    # Rules
    if num <= 16:
        result = "AG-1"
    if 24 >= num >= 17:
        result = "AG-2"
    if 29 >= num >= 25:
        result = "AG-3"
    if 39 >= num >= 30:
        result = "AG-4"
    if 49 >= num >= 40:
        result = "AG-5"
    if 59 >= num >= 50:
        result = "AG-6"
    if num >= 60:
        result = "AG-7"
    if num == np.nan:
        result = np.nan
    return result

# Get the dataset
dataset = pd.read_csv("../Insurance_Data_and_Description_CW1.csv")
data = pd.read_csv("../Insurance_Data_and_Description_CW1.csv")

# Exploratory Data Analysis
initial_eda = eda(dataset)

# Data Cleaning and Data Preparation
# (2) Find and describe any issues with the data. 
# - Wrong data type specified: 
        # a) Contract sum --> Object
        # b) Closing Date --> Object
        # c) Age --> Float
# - Misspelled inputs (Data Entry Problem):
        # a) Executive Employee spelled as Executive emplyee
# - Conflict in amount specification:
        # a) Contract sum specifies 2 different formats for collecting values.
           # Numbers specified in 000's and with 'k' representing values in 
           # thousands.
# - Missing values in Data:
        # a) Product has 11 missing values.
        # b) Profession has 18 missing values.
        # c) Age has 10 missing values.
        # d) Contract sum has 13 missing values.
        
# (2 - Fixes) 
# ---> Replace Executive emplyee with Executive employee
dataset = dataset.replace({"Executive emplyee": "Executive employee"})
data_unique = initial_eda["data_unique"]
data_unique["Profession"][data_unique["Profession"] == "Executive emplyee"] = "Executive employee" 
# ---> Fix missing values
numeric_data = dataset.select_dtypes("number")
categorical_data = dataset.select_dtypes(object)
                # Fixing Missing Values for Categorical Data using MODE
imputer1 = SimpleImputer(strategy = "most_frequent")
dataset[categorical_data.columns] = imputer1.fit_transform(dataset[categorical_data.columns])
                # Fixing Missing Values for Numeric Data using the MEDIAN
imputer2 = SimpleImputer(strategy = "median")
dataset[numeric_data.columns] = imputer2.fit_transform(dataset[numeric_data.columns])

# (1) List all professionals and products in the dataset.
professionals = [individuals for individuals in data_unique["Profession"] if isinstance(individuals, str)]
products = [product for product in data_unique["Product"] if isinstance(product, str)]

# (3) Clean and transform the data into the correct data types. 
# ---> Fix the Closing Date column
dataset["Closing Date"] = pd.to_datetime(dataset["Closing Date"])
# ---> Fix the Contract sum column
dataset["Contract sum"] = dataset["Contract sum"].str.replace(",", "")
dataset["Contract sum"] = dataset["Contract sum"].str.replace("K", "000")
dataset["Contract sum"] = dataset["Contract sum"].astype(np.int64)
# ---> Fix the Age column
dataset["Age"] = dataset["Age"].astype(np.int64)
# ---> Fix the ID column
dataset["ID"] = dataset["ID"].astype(np.int64)
# ---> Fix the Age column
dataset["Region"] = dataset["Region"].astype(np.int64)

# (4) Add a new column “Age Group” and fill up its data according to the criteria below:
# Value Criteria 
# AG-1 <=16
# AG-2 17-24
# AG-3 25-29
# AG-4 30-39
# AG-5 40-49
# AG-6 50-59
# AG-7 60+

# Creating the AGE GROUP COLUMN
dataset["Age Group"] = dataset["Age"].apply(add_age_group)

# (5) Rank region by total insurance product.
ranked_region = dataset[["Product", "Region"]].groupby("Region").count().astype(int).reset_index()
ranked_region["Rank Region"] = ranked_region["Product"].astype(int).rank(ascending = False)
ranked_region = ranked_region.sort_values("Rank Region", ascending = True)

# (6) Find total insurance product by profession.
insurance_by_profession = dataset[["Product", "Profession"]].groupby("Profession").count().astype(int).reset_index()
insurance_by_profession = insurance_by_profession.sort_values("Product", ascending = False)

# Exploratory Data Analysis
eda_clean_data = eda(dataset)

# (7) Find correlations between product, profession and contract sum. What are your conclusions? 
    # ---> Find correlations between product, profession and contract sum.
# 2 categorical data given --> (Product and Profession)
# 1 numeric column data given --> Contract Sum
correlation_data = dataset[["Product", "Profession", "Contract sum"]]

    # ---> Checking correlation between Product and Profession
contingency_table = pd.crosstab(correlation_data["Product"], correlation_data["Profession"])
chi2_stat, p_val, dof, expected  = chi2_contingency(contingency_table)
print("\nTITLE: Correlation between Product and Profession\n")
print(f"Chi-square statistic: {chi2_stat}")
print(f"P-value: {p_val}")
print(f"Degrees of freedom: {dof}")

# Determining whether to accept or reject the null hypothesis
alpha = 0.05  # Significance level
if p_val < alpha:
    print("\nReject the null hypothesis: \n    There is a significant relationship between the product and professions.\n")
else:
    print("\nAccept the null hypothesis: \n    There is no significant relationship between the product and professions.\n")


    # ---> Checking correlation between Contract Sum and Product
grouped_data = [correlation_data["Contract sum"][correlation_data["Product"] == category] for category in correlation_data["Product"].unique()]
f_statistic, p_value = f_oneway(*grouped_data)
print("\nTITLE: Correlation between Contract Sum and Product\n")
print("F-statistic:", f_statistic)
print("p-value:", p_value)

# Interpret the results
alpha = 0.05  # Significance level
if p_value < alpha:
    print("\nReject the null hypothesis: \n    There is a significant difference between the contract sum and product group means.\n")
else:
    print("\nAccept the null hypothesis: \n    There is no significant difference between the contract sum and product group means.\n")
    
    
    # ---> Checking correlation between Contract Sum and Profession
grouped_data = [correlation_data["Contract sum"][correlation_data["Profession"] == category] for category in correlation_data["Profession"].unique()]
f_statistic, p_value = f_oneway(*grouped_data)
print("\nTITLE: Correlation between Contract Sum and Profession\n")
print("F-statistic:", f_statistic)
print("p-value:", p_value)

# Interpret the results
alpha = 0.05  # Significance level
if p_value < alpha:
    print("\nReject the null hypothesis: \n    There is a significant difference between the contract sum and profession group means.\n")
else:
    print("\nAccept the null hypothesis: \n    There is no significant difference between the contract sum and profession group means.\n")
    
    
"""
Correlation matrix is created to measure the level of linear relationship 
between 'numeric' variables. Finding direct correlation between categorical and
numerical features isn't apprioprate. 

To find the correlations between these features, one technique we can employ 
is to employ the use of Chi Square and ANOVA which measure level of correlation
or association between categorical variables and categorical to numeric variables. 

link1: https://thinkingneuron.com/how-to-measure-the-correlation-between-two-categorical-variables-in-python/
link2: https://thinkingneuron.com/how-to-measure-the-correlation-between-a-numeric-and-a-categorical-variable-in-python/

chi-square link: https://www.mathsisfun.com/data/chi-square-test.html
useful1: https://www.youtube.com/watch?v=ChLO7wwt7h0
useful2: https://www.youtube.com/watch?v=I10q6fjPxJ0
useful3: https://www.youtube.com/watch?v=6E6pB5JFLgM
"""
    # ---> What are your conclusions?
# ...
# ...
# ...
# ...
# ...
# ...
# ...
# ...
# ...
# ...

# (8) Calculate and visualise products against age group. Describe your findings.
    # Calculate products against age group.
data = data.dropna(subset = "Age")
data["Age Group"] = data["Age"].apply(add_age_group)
    # ---> How many age groups using a particular product.
products_age_group = data[["Product", "Age Group"]]
products_age_group = products_age_group.groupby("Age Group").count().reset_index().sort_values("Product", ascending = False)
    
    # ---> Visualise products against age group
plt.figure(figsize = (15, 10))
colormap = plt.cm.OrRd
plt.grid(True, alpha = 0.5)
container = plt.bar(products_age_group["Age Group"], 
                    products_age_group["Product"], 
                    color = colormap(np.linspace(0.1, 1, num = len(products_age_group["Age Group"]))))
plt.bar_label(container, 
              labels = products_age_group["Product"], 
              padding = 10)
plt.plot(products_age_group["Age Group"], 
         products_age_group["Product"], 
         marker = "o", 
         linestyle = "--", 
         color = "orange", 
         markersize = 10)
plt.title("Analyzing number of insurace products across different age groups", 
          pad = 10, 
          fontsize = 20)
plt.xlabel("Age Groups.", labelpad= 10)
plt.ylabel("Number of insurance products undertaking.", labelpad = 10)
plt.xticks(rotation = 45)
plt.tight_layout()
plt.show()

    # ---> Findings
"""
Age groups:
    AG-1 --> People who are less than or 16 years old.
    AG-2 --> People who are older than 16 years but less than 24 years old.
    AG-3 --> People who are older than 24 years but less than 29 years old.
    AG-4 --> People who are older than 29 years but less than 39 years old.
    AG-5 --> People who are older than 39 years but less than 49 years old.
    AG-6 --> People who are older than 49 years but less than 59 years old.
    AG-7 --> People who are 60 years and above.
    
Analyzing the number of insurance products undertaking across different age 
groups, we find out that age group 5(AG-5) which consists of people within the 
ages 40 to 49 have the highest number of insurance products undertaking with 
3428 insurance products. Age group 5 is followed closely age group 4 and 
age group 6 with insurance products undertaking of 3272 and 3082 respectively.

The age group with the least insurance products undertaking with 155 insurance
products is age group 1. 

It is also worth noting the 2 deeps(decline) in our graph illustrating the 
number of insurance products for each age group. The first deep between age 
group 7 and age group 3, the second, between age group 2 and age group 1. 

The first deep lets us understand that people below 30 years tend to be less 
interested in getting insured as compared to the elderly. This is illustrated
by the deep in age group 7 from 2646 insurance products to age group 3 of 1138
insurance products. The second deep between age group 2 and age group 1
highlights the least interested group. Memebers of age group 1 tend to have 
little or no interest getting insured. This could be because members lack 
understanding of the benefits of being insured or not being in a position to 
take up some of the insurance policies like household, car, and life whuch require some
level of individual stability, position, and commitment.

These findings also take into account the 11 missing values which were dropped
from the data before analysis and creating our graphs. This process is done
to avoid creating any bias between classes when analysis.
"""
