###-cleaning

import time

import numpy as np
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

URL = ("https://raw.githubusercontent.com/datasciencedojo/datasets/"
       "master/titanic.csv")
LOCAL_FILE = "titanic.csv"

def line(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)


try:
    df = pd.read_csv(LOCAL_FILE)
    print(f"Loaded '{LOCAL_FILE}' from disk")
except FileNotFoundError:
    df = pd.read_csv(URL)
    df.to_csv(LOCAL_FILE, index=False)
    print("Downloaded dataset from URL")

line("2. INSPECTING THE DATA")
print("Shape (rows, columns):", df.shape)
print("\nFirst 5 rows:")
print(df.head())
print("\nInfo:")
df.info()
print("\nStatistical summary:")
print(df.describe())
print("\nMissing values per column:")
print(df.isnull().sum())
print("\nDuplicate rows:", df.duplicated().sum())

# ------------------------------------------------------------ 3. CLEAN
line("3. CLEANING THE DATA")

# 3a. Missing values
df["Age"] = df["Age"].fillna(df["Age"].median())            # numeric -> median
df["Embarked"] = df["Embarked"].fillna(df["Embarked"].mode()[0])  # category -> mode
df["Cabin"] = df["Cabin"].fillna("Unknown")
print("Missing values after filling:", df.isnull().sum().sum())

# 3b. Duplicates
before = len(df)
df = df.drop_duplicates()
print(f"Duplicates removed: {before - len(df)}")

# 3c. Incorrect data types
df["Survived"] = df["Survived"].astype("bool")
df["Pclass"] = df["Pclass"].astype("category")
df["Sex"] = df["Sex"].astype("category")
df["Embarked"] = df["Embarked"].astype("category")
df["Age"] = df["Age"].astype(int)
print("\nData types after conversion:")
print(df.dtypes)

# ------------------------------------------------------------ 4. FILTER
line("4. FILTERING")
females_first = df[(df["Sex"] == "female") & (df["Pclass"] == 1)]
print("First-class female passengers:", len(females_first))

children_survived = df[(df["Age"] < 12) & (df["Survived"])]
print("Children (<12) who survived:", len(children_survived))
print(children_survived[["Name", "Age", "Pclass"]].head())

# ------------------------------------------------------------ 5. SORT
line("5. SORTING")
print("Top 5 highest fares:")
print(df.sort_values("Fare", ascending=False)[["Name", "Pclass", "Fare"]].head())

print("\nOldest 5 passengers:")
print(df.sort_values("Age", ascending=False)[["Name", "Age"]].head())

# ------------------------------------------------------------ 6. GROUP & AGGREGATE
line("6. GROUPING & AGGREGATION")
print("Survival rate by sex:")
print(df.groupby("Sex", observed=True)["Survived"].mean().round(3))

print("\nSurvival rate by class:")
print(df.groupby("Pclass", observed=True)["Survived"].mean().round(3))

print("\nClass-wise summary:")
summary = df.groupby("Pclass", observed=True).agg(
    passengers=("PassengerId", "count"),
    avg_age=("Age", "mean"),
    avg_fare=("Fare", "mean"),
    max_fare=("Fare", "max"),
).round(2)
print(summary)

print("\nSurvival rate by Sex and Class:")
print(df.pivot_table(values="Survived", index="Sex", columns="Pclass",
                     aggfunc="mean", observed=True).round(3))

# ------------------------------------------------------------ 7. NUMPY vs LOOP
line("7. NUMPY VECTORISED vs PYTHON LOOP")
# Task: add 10% tax to every fare. Repeat the data to make timing meaningful.
fares = np.tile(df["Fare"].to_numpy(), 1000)          # ~890,000 values
print("Number of values:", len(fares))

# Python loop
start = time.perf_counter()
loop_result = []
for f in fares:
    loop_result.append(f * 1.10)
loop_time = time.perf_counter() - start

# NumPy vectorised
start = time.perf_counter()
vector_result = fares * 1.10
numpy_time = time.perf_counter() - start

print(f"Python loop time : {loop_time:.5f} seconds")
print(f"NumPy time       : {numpy_time:.5f} seconds")
print(f"NumPy is about {loop_time / numpy_time:.0f}x faster")
print("Results identical:", np.allclose(loop_result, vector_result))

# ------------------------------------------------------------ 8. SAVE
df.to_csv("titanic_cleaned.csv", index=False)
print("\nCleaned data saved to 'titanic_cleaned.csv'")
