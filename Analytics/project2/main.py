# =====================================================================
#
#   ___ ____ _   _   ____   _    __  __ _____ ____    _    ____  _____ ____
#  |_ _/ ___| \ | | / ___| / \  |  \/  | ____|  _ \  / \  / ___|| ____/ ___|
#   | | |  _|  \| || |  _ / _ \ | |\/| |  _| | |_) |/ _ \ \___ \|  _| \___ \
#   | | |_| | |\  || |_| / ___ \| |  | | |___|  _ </ ___ \ ___) | |___ ___) |
#  |___\____|_| \_| \____/_/   \_\_|  |_|_____|_| \_/_/   \_\____/|_____|____/
#
#   ======================  IGN GAME REVIEWS  ============================
#
#   PROJECT NAME : IGN GAME REVIEWS - What Do Two Decades of Game Scores Tell Us?
#   DATASET      : ign.csv  (one row per reviewed game: title, platform,
#                  score, genre, editors_choice, release date)
#   TOOLS USED   : Pandas (data), NumPy (maths), Matplotlib (graphs)
#   STORY: Every game on IGN gets a score out of 10. In this project we
#          load the reviews, clean them, draw graphs and answer three
#          questions:
#            1. Have game scores changed over time?
#            2. Which platforms and genres have the most highly rated games?
#            3. Do "Editors' Choice" games really score higher?
#
#   HOW TO RUN : keep main.py and ign.csv in the same folder, then
#                python main.py
#   NOTE       : All graphs are saved automatically inside a folder called
#                "graphs" (created for you if it does not exist)
# =====================================================================


# =====================================================================
# IMPORTS  (everything the project needs, with the reason for each)
# =====================================================================
import os                          # to find the file paths and create the "graphs" folder
import pandas as pd                # to load the CSV and work with tables (DataFrame)
import numpy as np                 # for maths: np.diff, np.polyfit, np.select
import matplotlib.pyplot as plt    # to draw and save the graphs


# =====================================================================
# SETTINGS  (change them here only, nowhere else)
# =====================================================================
# BASE_DIR is the folder where main.py lives, so the project works
# no matter which folder you run the command from.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CSV_FILE = os.path.join(BASE_DIR, "ign.csv")         # the dataset
GRAPH_FOLDER = os.path.join(BASE_DIR, "graphs")      # where all graphs are saved

# The data has only 22 release years, and 1970 has just ONE game.
# A year needs at least this many games before its average is trusted
# for trends, growth and rankings.
MIN_GAMES_PER_YEAR = 20

# Create the graphs folder. exist_ok=True means "no error if it already exists"
os.makedirs(GRAPH_FOLDER, exist_ok=True)


# =====================================================================
# SCENARIO 1 : Data Loading & Preprocessing
# =====================================================================
"""You are given the ign.csv dataset containing game reviews.
Tasks:
1. Load the dataset using Pandas.
2. Display: first 5 rows (head), last 5 rows (tail), and the shape.
3. Remove the unnecessary column "Unnamed: 0" (index column).
4. Check for missing values in score, genre and platform.
5. Fill numeric column score with the mean, and categorical column genre with the mode.
6. Ensure correct data types: score -> float; release_year, release_month, release_day -> int."""

print("\n" + "=" * 60)
print("SCENARIO 1 : Data Loading & Preprocessing")
print("=" * 60)

# 1. Load the dataset
df = pd.read_csv(CSV_FILE)

# 2. Display first 5 rows, last 5 rows and the shape
print("\nFirst 5 rows (head):")
print(df.head())

print("\nLast 5 rows (tail):")
print(df.tail())

print("\nShape of dataset (rows, columns):", df.shape)

# 3. Remove the unnecessary index column "Unnamed: 0"
df = df.drop(columns=["Unnamed: 0"])
print("\nColumns after removing 'Unnamed: 0':")
print(list(df.columns))

# 4. Check for missing values in score, genre and platform
print("\nMissing values before cleaning:")
print(df[["score", "genre", "platform"]].isnull().sum())

# 5. Handle missing values
# Numeric column -> fill with the MEAN (the average score of all games)
df["score"] = df["score"].fillna(df["score"].mean())

# Categorical column -> fill with the MODE (the most common genre)
# mode() can return more than one value if there is a tie, so [0] takes the first one
df["genre"] = df["genre"].fillna(df["genre"].mode()[0])

print("\nMissing values after cleaning:")
print(df[["score", "genre", "platform"]].isnull().sum())

# 6. Ensure correct data types
df["score"] = df["score"].astype(float)                 # score is a decimal number
for col in ["release_year", "release_month", "release_day"]:
    df[col] = df[col].astype(int)                       # dates are whole numbers

print("\nData types after conversion:")
print(df.dtypes)


# =====================================================================
# SCENARIO 2 : Line Graph (Score Trend) + Save
# =====================================================================
"""You want to analyze how game scores change over time.
Tasks:
1. Group data by release_year.
2. Calculate average score per year using Pandas.
3. Convert results into NumPy arrays.
4. Plot a line graph: X-axis -> release_year, Y-axis -> average score.
5. Add title "Average Game Score Over Years" and axis labels.
6. Save the graph as avg_score_trend.png."""

print("\n" + "=" * 60)
print("SCENARIO 2 : Average Game Score Over Years (Line Graph)")
print("=" * 60)

# 1 & 2. Group by release_year and average the score for each year
# (1970 has only one game, so its point is not reliable - see Scenario 5)
avg_by_year = df.groupby("release_year")["score"].mean()
print(avg_by_year.head())

# 3. Convert the results into NumPy arrays (x-values and y-values for plotting)
years = avg_by_year.index.to_numpy()
avg_scores = avg_by_year.to_numpy()

# 4 & 5. Plot the line graph with title and axis labels
plt.figure(figsize=(11, 5))
plt.plot(years, avg_scores, marker="o", color="darkblue")
plt.title("Average Game Score Over Years")
plt.xlabel("Release Year")
plt.ylabel("Average Score")
plt.grid(True, alpha=0.3)
plt.tight_layout()

# 6. Save the graph
plt.savefig(os.path.join(GRAPH_FOLDER, "avg_score_trend.png"), dpi=150)
plt.show()
plt.close()


# =====================================================================
# SCENARIO 3 : Filtering + Bar Chart + Save
# =====================================================================
"""You want to compare top platforms.
Tasks:
1. Filter the dataset where score > 7.
2. Count the number of high-rated games per platform.
3. Select the top 10 platforms using Pandas.
4. Convert the data into NumPy arrays.
5. Plot a bar chart: X-axis -> platform, Y-axis -> count of games.
6. Rotate the x-axis labels for readability. Save as top_platforms_bar.png."""

print("\n" + "=" * 60)
print("SCENARIO 3 : Top Platforms by High-Rated Games (Bar Chart)")
print("=" * 60)

# 1. Filter: keep only games with a score above 7 (strictly greater than 7)
high_rated = df[df["score"] > 7]
print("High-rated games (score > 7):", len(high_rated), "out of", len(df))

# 2. Count the number of high-rated games per platform
platform_counts = high_rated.groupby("platform").size()

# 3. Sort from biggest to smallest and keep only the top 10 platforms
top10_platforms = platform_counts.sort_values(ascending=False).head(10)
print("\nTop 10 platforms:")
print(top10_platforms)

# 4. Convert to NumPy arrays
platform_names = top10_platforms.index.to_numpy()
platform_values = top10_platforms.to_numpy()

# 5 & 6. Bar chart with rotated labels
plt.figure(figsize=(12, 6))
plt.bar(platform_names, platform_values, color="steelblue")
plt.title("Top 10 Platforms by High-Rated Games (Score > 7)")
plt.xlabel("Platform")
plt.ylabel("Number of Games (Score > 7)")
plt.xticks(rotation=45, ha="right")        # rotate names so they do not overlap
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "top_platforms_bar.png"), dpi=150)
plt.show()
plt.close()


# =====================================================================
# SCENARIO 4 : Aggregation + Pie Chart + Save
# =====================================================================
"""You want to analyze genre distribution.
Tasks:
1. Count the number of games per genre.
2. Select the top 5 genres using Pandas.
3. Prepare labels and values.
4. Plot a pie chart: labels -> genre, values -> count.
5. Add percentage labels (autopct). Save as genre_distribution.png."""

print("\n" + "=" * 60)
print("SCENARIO 4 : Genre Distribution (Pie Chart)")
print("=" * 60)

# 1 & 2. Count games per genre and keep the top 5
genre_counts = df["genre"].value_counts()
top5_genres = genre_counts.head(5)
print(top5_genres)

# 3. Prepare labels and values as NumPy arrays
genre_labels = top5_genres.index.to_numpy()
genre_values = top5_genres.to_numpy()

# 4 & 5. Pie chart. autopct="%1.1f%%" writes each slice's percentage with one decimal.
# The percentages are shares of the top 5 genres only.
plt.figure(figsize=(8, 8))
plt.pie(genre_values, labels=genre_labels, autopct="%1.1f%%", startangle=90)
plt.title("Genre Distribution (Top 5 Genres)")
plt.axis("equal")                          # keeps the pie perfectly round
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "genre_distribution.png"), dpi=150)
plt.show()
plt.close()


# =====================================================================
# SCENARIO 5 : Advanced Analysis + Multiple Graphs
# =====================================================================
"""You are asked to perform a detailed analysis of review patterns.
Part 1 - Feature Engineering:
  1. Create score_category: score >= 9 -> "Excellent", 7 <= score < 9 -> "Good", < 7 -> "Average".
  2. Convert editors_choice: Y -> 1, N -> 0.
Part 2 - NumPy Analysis:
  3. Use np.diff() on the average yearly scores to get the yearly score growth.
Part 3 - Visualizations:
  Line graph of average score per year; stacked bar chart of score_category per year;
  histogram of score.
Part 4 - Save all graphs: score_trend.png, score_category_stacked.png, score_distribution.png.
Part 5 - Insights: highest-score years, whether high scores increased over time,
  and whether editors_choice correlates with high scores."""

print("\n" + "=" * 60)
print("SCENARIO 5 : Advanced Analysis + Multiple Graphs")
print("=" * 60)

# ---- Part 1a. Feature engineering: score_category ----
# np.select checks the conditions in order and picks the matching label.
# "default" is used when none of the conditions is true (score < 7).
df["score_category"] = np.select(
    [df["score"] >= 9, (df["score"] >= 7) & (df["score"] < 9)],
    ["Excellent", "Good"],
    default="Average",
)
print("Count of each score category:")
print(df["score_category"].value_counts())

# ---- Part 1b. Convert editors_choice: Y -> 1, N -> 0 ----
df["editors_choice"] = df["editors_choice"].map({"Y": 1, "N": 0})
print("\nEditors' Choice values after conversion:")
print(df["editors_choice"].value_counts())

# ---- Part 2. NumPy analysis: yearly growth of the average score ----
# Year summary: average score AND number of games for each year
year_summary = df.groupby("release_year")["score"].agg(["mean", "count"])

# Keep only the years with enough games (see MIN_GAMES_PER_YEAR in SETTINGS)
reliable = year_summary[year_summary["count"] >= MIN_GAMES_PER_YEAR]
rel_years = reliable.index.to_numpy()
rel_avg = reliable["mean"].to_numpy()

print(f"\nYears used for trend analysis (>= {MIN_GAMES_PER_YEAR} games): "
      f"{len(rel_years)} years, {rel_years[0]} to {rel_years[-1]}")
print("Years left out (too few games):", sorted(int(y) for y in set(years) - set(rel_years)))

# Check that the years are continuous (no gaps), so growth between neighbours is fair
if np.all(np.diff(rel_years) == 1):
    print("The selected years are continuous, so the yearly growth is reliable.")
else:
    print("Note: some years are missing, so growth across the gaps is approximate.")

# np.diff gives (next value - current value): for N years we get N-1 growth values
growth = np.diff(rel_avg)
growth_years = rel_years[1:]          # each growth value belongs to the later year

biggest_rise = growth.argmax()
biggest_fall = growth.argmin()
print(f"Biggest yearly rise in average score : +{growth[biggest_rise]:.2f} in {growth_years[biggest_rise]}")
print(f"Biggest yearly drop in average score : {growth[biggest_fall]:.2f} in {growth_years[biggest_fall]}")

# Trend line: np.polyfit(x, y, 1) gives the best straight line. Its first value is the slope.
slope, intercept = np.polyfit(rel_years, rel_avg, 1)
trend_line = slope * rel_years + intercept

# ---- Part 3a. Line graph: average score per release_year (with trend line) ----
plt.figure(figsize=(11, 5))
plt.plot(rel_years, rel_avg, marker="o", color="darkblue", label="Average score")
plt.plot(rel_years, trend_line, linestyle="--", color="red", label=f"Trend ({slope:+.3f} per year)")
plt.title(f"Trend of Average Game Score per Release Year (years with {MIN_GAMES_PER_YEAR}+ games)")
plt.xlabel("Release Year")
plt.ylabel("Average Score")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "score_trend.png"), dpi=150)
plt.show()
plt.close()

# ---- Part 3b. Stacked bar chart: how many games are in each score_category per year ----
# crosstab counts games per (year, category). Columns are put in a fixed order.
category_table = pd.crosstab(df["release_year"], df["score_category"])
category_table = category_table[["Excellent", "Good", "Average"]]

plt.figure(figsize=(12, 6))
bottom = np.zeros(len(category_table))           # where the next layer starts
bar_years = category_table.index.to_numpy()
for category, color in zip(["Excellent", "Good", "Average"], ["gold", "tab:green", "tab:gray"]):
    values = category_table[category].to_numpy()
    plt.bar(bar_years, values, bottom=bottom, label=category, color=color)
    bottom = bottom + values                     # the next layer sits on top of this one

plt.title("Score Categories per Release Year (Stacked)")
plt.xlabel("Release Year")
plt.ylabel("Number of Games")
plt.legend()
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "score_category_stacked.png"), dpi=150)
plt.show()
plt.close()

# ---- Part 3c. Histogram: distribution of all scores ----
mean_score = df["score"].mean()
plt.figure(figsize=(10, 5))
plt.hist(df["score"].to_numpy(), bins=20, color="purple", edgecolor="black")
plt.axvline(mean_score, color="red", linestyle="--", label=f"Mean = {mean_score:.2f}")
plt.title("Distribution of Game Scores")
plt.xlabel("Score")
plt.ylabel("Number of Games")
plt.legend()
plt.tight_layout()

plt.savefig(os.path.join(GRAPH_FOLDER, "score_distribution.png"), dpi=150)
plt.show()
plt.close()

# ---- Part 5. Insights ----
print("\n" + "-" * 60)
print("INSIGHTS")
print("-" * 60)

# (a) Which years had the highest average scores? (only years with enough games)
top_years = reliable.sort_values("mean", ascending=False).head(5)
print("\n(a) Years with the highest average scores (year, average, number of games):")
print(top_years.round(2))

# (b) Did high scores increase over time?
print(f"\n(b) Trend slope: {slope:+.4f} points per year.")
if slope > 0:
    print("    Average scores have been INCREASING slightly over time.")
else:
    print("    Average scores have been DECREASING slightly over time.")

share_excellent = (df["score_category"] == "Excellent").groupby(df["release_year"]).mean() * 100
early_share = share_excellent.loc[rel_years[:5]].mean()
late_share = share_excellent.loc[rel_years[-5:]].mean()
print(f"    Share of 'Excellent' games: {early_share:.1f}% in the first 5 reliable years, "
      f"{late_share:.1f}% in the last 5.")

# (c) Does Editors' Choice correlate with high scores?
avg_by_choice = df.groupby("editors_choice")["score"].mean()
correlation = df["editors_choice"].corr(df["score"])
print(f"\n(c) Average score of Editors' Choice games (1): {avg_by_choice[1]:.2f}")
print(f"    Average score of other games (0)         : {avg_by_choice[0]:.2f}")
print(f"    Correlation between editors_choice and score: {correlation:.2f}")
if correlation > 0.3:
    print("    Editors' Choice games are clearly linked with HIGH scores.")
elif correlation > 0:
    print("    Editors' Choice games have slightly higher scores.")
else:
    print("    No positive link between Editors' Choice and high scores.")


# =====================================================================
#   END OF PROJECT - IGN GAME REVIEWS
#   All 5 scenarios done. Check the "graphs" folder for the saved images.
# =====================================================================
