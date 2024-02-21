# -*- coding: utf-8 -*-
"""
Cleaning and preprocessing data scraped from https://books.toscrape.com/
Please refer to notebook for an even better breadown of the steps and process
for all questions answered. 
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from typing import Union

# ---> QUESTIONS
# a. Collect 1000 (or as many as possible) items from the website and save them to
# csv(s) files.
#         The data collected should include:
#         1. Title
#         2. Rating
#         3. Price
#         4. Stock availability (Boolean)
#         5. UPC
#         6. Quantity available
#         7. Category
#         (10 marks)

# b. Identify any problems with the data and clean accordingly. (5 marks)
# c. Calculate the total value of each category. Which category is the most valuable? (5 marks)
# d. Which category with more than 10 titles has the highest percentage of books
# rated 4 stars or higher?
# (5 marks)
# e. Compare the average ratings of each category. What are your conclusions? 
# (10 marks)

# Define relevant functions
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
    data_more_descriptive_stats = dataset.describe(include = "all")
    data_correlation_matrix = dataset.corr(numeric_only = True)
    data_distinct_count = dataset.nunique()
    data_count_duplicates = dataset.duplicated().sum()
    data_count_null = dataset.isnull().sum()
    data_total_null = dataset.isnull().sum().sum()
    for each_column in dataset.columns:
        data_unique[each_column] = dataset[each_column].unique()
    for each_column in dataset.select_dtypes(object).columns:
        data_category_count[each_column] = dataset[each_column].value_counts()
    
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

def convert_stock_to_boolean(row: str) -> bool:
    """
    This function is created for the availability column in the dataset. It takes 
    each row in the availability column and converts it to boolean TRUE if the book is
    in stock or boolean FALSE if it is not.

    Parameters
    ----------
    row : str
        Each row of the availability column.

    Returns
    -------
    bool
        Returns boolean of TRUE if the book is in stock, else FALSE.

    """
    if row.strip() == "In stock":
        return True
    else:
        return False

def convert_rating_to_int(row: str) -> Union[int, float]:
    """
    This function is created for the rating column in the dataset. It takes 
    each row in the ratings column and converts it to its numerical representation.

    Parameters
    ----------
    row : str
        Each row of the ratings column.

    Returns
    -------
    Union[int, float]
        Returns an integer which is the numerical representation of the ratings
        column or np.nan which is of type float.

    """
    if row.strip() == "One":
        return 1
    elif row.strip() == "Two":
        return 2
    elif row.strip() == "Three":
        return 3
    elif row.strip() == "Four":
        return 4
    elif row.strip() == "Five":
        return 5
    else:
        return np.nan

def get_number_of_books(row) -> int:
    """
    This function is applied on a dataset to get the total number of books for
    each category.

    Parameters
    ----------
    row : pd.DataFrame
        Takes a pandas dataframe and goes through the rows working with the 
        category and count columns.

    Returns
    -------
    int
        Returns an integer representing the total number of books for that category.

    """
    category = row["Category"]
    number_of_books = int(categories[categories["Category"] == category]["Count"].values)
    return number_of_books
    
def percentage_above_or_equal_to_4rating(row) -> Union[int, float]:
    """
    This function is applied on a dataset to get the percentage of books with 4
    star rating and above for each category. This function uses the get_number_of_books
    function to get the numbers of books which will be used to create this function.

    Parameters
    ----------
    row : pd.DataFrame
        Takes a pandas dataframe and goes through the rows working with the 
        count columns.

    Returns
    -------
    Union[int, float]
        An integer or floated value specifying the percentage of books with 4
        star rating and above for each category.

    """
    number_of_books = get_number_of_books(row)
    number = row["Count"]
    return (number/number_of_books) * 100
    

# Get scraped data
dataset = pd.read_csv("../../generated_data/scraped_books_data_2024-02-11.csv")

# STEP 1: Understanding the data
# Exploratory Data Analysis
initial_eda = eda(dataset)



# # STEP 2: Issues identified
# 1) Convert the STOCK AVAILABILITY column to BOOLEAN
# 2) Convert the RATING column to integer of numeric values 
# 3) Convert the price column to floated values
# 4) Convert the quantity column to numeric values

    # ---> Solution 1: Convert the STOCK AVAILABILITY column to BOOLEAN
dataset["Availability"] = dataset["Availability"].apply(convert_stock_to_boolean).astype(bool)

    # ---> Solution 2: Convert the RATING column to integer of numeric values 
dataset["Rating"] = dataset["Rating"].apply(convert_rating_to_int)

    # ---> Solution 3: Convert the price column to floated values
dataset["Price"] = dataset["Price"].astype(float)

    # ---> Solution 4: Convert the quantity column to numeric values 
dataset["Quantity_Available"] = dataset["Quantity_Available"].astype(int)

# Exploratory Data Analysis
clean_eda = eda(dataset)



# STEP 3: Calculate the total value of each category. Which category is the most valuable?
    # ---> Calculate the total value of each category.
total_value_category = dataset[["Price", "Category"]].groupby("Category").sum()
total_value_category = total_value_category.reset_index().sort_values("Price", 
                                                                      ascending = False)
    # ---> Which category is the most valuable?
most_valuable = dataset[["Price", "Category"]].groupby("Category").sum()
most_valuable = most_valuable.reset_index().sort_values("Price", ascending = False)
most_valuable_category = most_valuable.iloc[0]

    # ---> Visualising the most valuable category
plt.figure(figsize = (30, 10))
colormap = plt.cm.OrRd
plt.grid(True, alpha = 0.2)
container = plt.bar(most_valuable["Category"], 
                    most_valuable["Price"], 
                    color = colormap(np.linspace(0.05, 1, num = len(most_valuable["Category"]))))
plt.bar_label(container, 
              labels = round(most_valuable["Price"], 1), 
              padding = 10)
plt.plot(most_valuable["Category"], 
         most_valuable["Price"], 
         marker = "o", 
         linestyle = "--", 
         color = "orange", 
         markersize = 8)
plt.title("Analyzing the most valuable category.", 
          pad = 10, 
          fontsize = 20)
plt.xlabel("Category.", labelpad= 10)
plt.ylabel("Price", labelpad = 10)
plt.xticks(rotation = 90)
plt.tight_layout()
plt.show()

"""
From our analysis, we find out the most valuable category is the DEFAULT category 
with a total price of $5227.7
"""



# STEP 4: Which category with more than 10 titles has the highest percentage of books
# rated 4 stars or higher?
    # ---> Get the number of categories with more than 10 titles - STAGE 1
categories = dataset["Category"].groupby(dataset["Category"]).count()
categories.name = "Count"
categories = categories.reset_index()
categories = categories[categories["Count"] >= 10]

    # ---> Get the number of categories with more than 10 titles - STAGE 2
columns = categories["Category"].values
filtered_data = dataset[dataset["Category"].isin(columns)]

    # ---> Category with highest percentage of books rated 4 stars or higher?
grouped_ratings = filtered_data[["Rating", "Category", "Title"]]
grouped_ratings = grouped_ratings.groupby(["Category", "Rating"]).count().reset_index()
grouped_ratings = grouped_ratings[grouped_ratings["Rating"].isin([4, 5])]

ratings = grouped_ratings[["Category", "Title"]].groupby("Category").sum().reset_index()
ratings = ratings.rename({"Title": "Count"}, axis = 1)

ratings["Number of books"] = ratings.apply(get_number_of_books, axis = 1)
ratings["%Ratings of 4Stars above"] = ratings.apply(percentage_above_or_equal_to_4rating, axis = 1)
category_highest_percent_rating_above4stars = ratings.sort_values("%Ratings of 4Stars above", ascending = False).iloc[[0, 1, 2]]

    # ---> Visualising category with highest percentage of books rated 4 stars or higher
ratings = ratings.sort_values("%Ratings of 4Stars above", ascending = False)
plt.figure(figsize = (30, 10))
colormap = plt.cm.OrRd
plt.grid(True, alpha = 0.2)
container = plt.bar(ratings["Category"], 
                    ratings["%Ratings of 4Stars above"], 
                    color = colormap(np.linspace(0.05, 1, num = len(ratings["Category"]))))
plt.bar_label(container, 
              labels = round(ratings["%Ratings of 4Stars above"], 1), 
              padding = 10)
plt.plot(ratings["Category"], 
         ratings["%Ratings of 4Stars above"], 
         marker = "o", 
         linestyle = "--", 
         color = "orange", 
         markersize = 8)
plt.title("Analyzing category with highest percentage of books rated 4 stars or higher.", 
          pad = 10, 
          fontsize = 20)
plt.xlabel("Category.", labelpad= 10)
plt.ylabel("Percentage of Ratings of 4 stars and above.", labelpad = 10)
plt.xticks(rotation = 90)
plt.tight_layout()
plt.show()

"""
From our analysis, we find out the category with the highest percentage of books
rated 4 stars or higher is the POETRY category. The POETRY category, with a rating
of 63.2%, is the category with the highest percentage of books rated 4 stars or
higher.
"""



# STEP 5: Compare the average ratings of each category. What are your conclusions? 
    # ---> Compare the average ratings of each category.
avg_rating = dataset[["Rating", "Category"]].groupby("Category").mean(numeric_only = True)
avg_rating = avg_rating.reset_index().sort_values("Rating", ascending = False)
    
    # ---> Visualise average ratings of each category
plt.figure(figsize = (30, 10))
colormap = plt.cm.OrRd
plt.grid(True, alpha = 0.2)
container = plt.bar(avg_rating["Category"], 
                    avg_rating["Rating"], 
                    color = colormap(np.linspace(0.05, 1, num = len(avg_rating["Category"]))))
plt.bar_label(container, 
              labels = round(avg_rating["Rating"], 1), 
              padding = 10)
plt.plot(avg_rating["Category"], 
         avg_rating["Rating"], 
         marker = "o", 
         linestyle = "--", 
         color = "orange", 
         markersize = 8)
plt.title("Analyzing average ratings of each category.", 
          pad = 10, 
          fontsize = 20)
plt.xlabel("Category.", labelpad= 10)
plt.ylabel("Rating.", labelpad = 10)
plt.xticks(rotation = 90)
plt.tight_layout()
plt.show()

"""
From our analysis, we learn that 3 categories have the highest average rating of
5.0 across all books sold, rated, and reviewed. The three categories with the 
highest average rating of 5.0 are:
    a) Erotica Category
    b) Adult Fiction Category
    c) Novels Category

At the lower end, we have 4 categories with a shared lowest rating of 1.0 across
all books sold, rated, and reviewed. The four categories with the 
lowest average rating of 1.0 are:
    a) Short Stories Category
    b) Crime Category
    c) Cultural Category
    d) Paranormal Category
"""
    