# ============================================================
# FastAPI TODO App + IGN Data Analysis (5 Scenarios)
# Base: test 3.py (SQLite CRUD)
# Scenarios: main(1).py (IGN Data Analysis)
# ============================================================

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # Allows Matplotlib to save charts in a FastAPI server
import matplotlib.pyplot as plt

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, Session


# ------------------------------------------------------------
# 1. CREATE FASTAPI APP
# ------------------------------------------------------------

app = FastAPI(title="TODO App + IGN Data Analysis")


# ------------------------------------------------------------
# 2. SQLITE DATABASE CONFIGURATION
# ------------------------------------------------------------

DATABASE_URL = "sqlite:///./todos.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


# ------------------------------------------------------------
# 3. DATABASE MODEL
# ------------------------------------------------------------

class TodoDB(Base):
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    completed = Column(Boolean, default=False)


Base.metadata.create_all(bind=engine)


# ------------------------------------------------------------
# 4. PYDANTIC SCHEMA
# ------------------------------------------------------------

class Todo(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    completed: bool = False


# ------------------------------------------------------------
# 5. DATABASE DEPENDENCY
# ------------------------------------------------------------

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ------------------------------------------------------------
# 6. TODO CRUD ROUTES
# ------------------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "FastAPI TODO with SQLite DB",
        "available_routes": [
            "/todos",
            "/todos/{todo_id}",
            "/scenario1",
            "/scenario2",
            "/scenario3",
            "/scenario4",
            "/scenario5",
            "/docs"
        ]
    }


# CREATE TODO
@app.post("/todos")
def create_todo(todo: Todo, db: Session = Depends(get_db)):
    existing = db.query(TodoDB).filter(TodoDB.id == todo.id).first()

    if existing:
        raise HTTPException(status_code=400, detail="ID already exists")

    new_todo = TodoDB(
        id=todo.id,
        title=todo.title,
        completed=todo.completed
    )

    db.add(new_todo)
    db.commit()
    db.refresh(new_todo)

    return {"message": "Todo created", "data": new_todo}


# READ ALL TODOS
@app.get("/todos")
def get_all_todos(db: Session = Depends(get_db)):
    todos = db.query(TodoDB).all()
    return {"count": len(todos), "data": todos}


# READ SINGLE TODO
@app.get("/todos/{todo_id}")
def get_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(TodoDB).filter(TodoDB.id == todo_id).first()

    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    return todo


# UPDATE TODO
@app.put("/todos/{todo_id}")
def update_todo(
    todo_id: int,
    updated: Todo,
    db: Session = Depends(get_db)
):
    todo = db.query(TodoDB).filter(TodoDB.id == todo_id).first()

    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    todo.title = updated.title
    todo.completed = updated.completed

    db.commit()
    db.refresh(todo)

    return {"message": "Updated successfully", "data": todo}


# DELETE TODO
@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    todo = db.query(TodoDB).filter(TodoDB.id == todo_id).first()

    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    db.delete(todo)
    db.commit()

    return {"message": "Deleted successfully"}


# ------------------------------------------------------------
# 7. IGN DATASET CONFIGURATION
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "ign.csv"
CHART_DIR = BASE_DIR / "ign_charts"
CHART_DIR.mkdir(exist_ok=True)


def load_and_preprocess_data():
    """
    Load IGN data and perform Scenario 1 preprocessing.
    Keep the dataset file named ign.csv in the same folder as this Python file.
    """

    if not CSV_PATH.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Dataset not found: {CSV_PATH}. Put ign.csv beside this Python file."
        )

    data = pd.read_csv(CSV_PATH)

    # Remove unnecessary index column if it exists
    data.drop(columns=["Unnamed: 0"], inplace=True, errors="ignore")

    # Check required columns
    required_columns = [
        "score", "genre", "platform", "release_year",
        "release_month", "release_day", "title", "editors_choice"
    ]

    missing_columns = [
        column for column in required_columns if column not in data.columns
    ]

    if missing_columns:
        raise HTTPException(
            status_code=400,
            detail=f"Required columns missing from IGN dataset: {missing_columns}"
        )

    # Convert score to numeric and fill missing values with mean
    data["score"] = pd.to_numeric(data["score"], errors="coerce")
    if data["score"].notna().any():
        data["score"] = data["score"].fillna(data["score"].mean())

    # Fill missing categorical values with mode
    for column in ["genre", "platform"]:
        mode_values = data[column].mode(dropna=True)
        if not mode_values.empty:
            data[column] = data[column].fillna(mode_values.iloc[0])

    # Convert release date columns to numeric, fill missing values,
    # and then convert to integer to avoid conversion errors.
    for column in ["release_year", "release_month", "release_day"]:
        data[column] = pd.to_numeric(data[column], errors="coerce")
        if data[column].notna().any():
            data[column] = data[column].fillna(data[column].median()).round().astype("int32")
        else:
            data[column] = data[column].fillna(0).astype("int32")

    data["score"] = data["score"].astype("float64")

    return data


def json_records(frame):
    """Convert a DataFrame to records that can safely be returned as JSON."""
    return frame.replace({np.nan: None}).to_dict(orient="records")


# ------------------------------------------------------------
# SCENARIO 1: DATA LOADING & PREPROCESSING
# ------------------------------------------------------------

@app.get("/scenario1")
def scenario1():
    data = load_and_preprocess_data()

    # Show first 5 and last 5 rows, shape, and missing values
    first_five = json_records(data.head())
    last_five = json_records(data.tail())
    dataset_shape = data.shape

    missing_after = data[
        ["score", "genre", "platform"]
    ].isnull().sum().to_dict()

    return {
        "scenario": "Scenario 1 - Data Loading & Preprocessing",
        "first_5_rows": first_five,
        "last_5_rows": last_five,
        "shape": {
            "rows": int(dataset_shape[0]),
            "columns": int(dataset_shape[1])
        },
        "missing_values_after_handling": {
            key: int(value) for key, value in missing_after.items()
        },
        "data_types": {
            "score": str(data["score"].dtype),
            "release_year": str(data["release_year"].dtype),
            "release_month": str(data["release_month"].dtype),
            "release_day": str(data["release_day"].dtype)
        }
    }


# ------------------------------------------------------------
# SCENARIO 2: LINE GRAPH (AVERAGE SCORE TREND)
# ------------------------------------------------------------

@app.get("/scenario2")
def scenario2():
    data = load_and_preprocess_data()

    grouped_year = data.groupby("release_year")["score"].mean()

    years = grouped_year.index.to_numpy()
    avg_scores = grouped_year.values

    plt.figure()
    plt.plot(years, avg_scores, marker="o")
    plt.title("Average Game Score Over Years")
    plt.xlabel("Release Year")
    plt.ylabel("Average Score")
    plt.tight_layout()

    chart_path = CHART_DIR / "avg_score_trend.png"
    plt.savefig(chart_path)
    plt.close()

    return {
        "scenario": "Scenario 2 - Line Graph (Score Trend)",
        "average_score_per_year": {
            str(int(year)): round(float(score), 2)
            for year, score in zip(years, avg_scores)
        },
        "chart_saved": str(chart_path)
    }


# ------------------------------------------------------------
# SCENARIO 3: FILTERING + BAR CHART
# ------------------------------------------------------------

@app.get("/scenario3")
def scenario3():
    data = load_and_preprocess_data()

    # Filter games where score > 7
    filtered_data = data[data["score"] > 7]

    # Count high-rated games per platform and select top 10
    top_rated_games = filtered_data.groupby("platform")["title"].count()
    top_10 = top_rated_games.sort_values(ascending=False).head(10)

    platforms = top_10.index.to_numpy()
    counts = top_10.values

    plt.figure()
    plt.bar(platforms, counts)
    plt.title("Top 10 Platforms by High-Rated Games")
    plt.xlabel("Platform")
    plt.ylabel("Number of Games")
    plt.xticks(rotation=45)
    plt.tight_layout()

    chart_path = CHART_DIR / "top_platforms_bar.png"
    plt.savefig(chart_path)
    plt.close()

    return {
        "scenario": "Scenario 3 - Filtering + Bar Chart",
        "filter_condition": "score > 7",
        "top_10_platforms": {
            str(platform): int(count)
            for platform, count in zip(platforms, counts)
        },
        "chart_saved": str(chart_path)
    }


# ------------------------------------------------------------
# SCENARIO 4: AGGREGATION + PIE CHART
# ------------------------------------------------------------

@app.get("/scenario4")
def scenario4():
    data = load_and_preprocess_data()

    # Count games per genre and select top 5
    genre_counts = data["genre"].value_counts()
    top_5 = genre_counts.head(5)

    genres = top_5.index.to_numpy()
    counts = top_5.values

    plt.figure()
    plt.pie(counts, labels=genres, autopct="%1.1f%%")
    plt.title("Genre Distribution")
    plt.tight_layout()

    chart_path = CHART_DIR / "genre_distribution.png"
    plt.savefig(chart_path)
    plt.close()

    return {
        "scenario": "Scenario 4 - Aggregation + Pie Chart",
        "top_5_genres": {
            str(genre): int(count)
            for genre, count in zip(genres, counts)
        },
        "chart_saved": str(chart_path)
    }


# ------------------------------------------------------------
# SCENARIO 5: ADVANCED ANALYSIS + MULTIPLE GRAPHS
# ------------------------------------------------------------

@app.get("/scenario5")
def scenario5():
    data = load_and_preprocess_data()

    # Part 1: Feature Engineering
    data["score_category"] = np.where(
        data["score"] >= 9,
        "Excellent",
        np.where(data["score"] >= 7, "Good", "Average")
    )

    data["editors_choice"] = (
        data["editors_choice"].map({"Y": 1, "N": 0})
    )

    # Part 2: NumPy Analysis
    yearly_avg = data.groupby("release_year")["score"].mean()

    years = yearly_avg.index.to_numpy()
    avg_scores = yearly_avg.values

    score_growth = np.diff(avg_scores)

    # Part 3A: Line Graph
    plt.figure()
    plt.plot(years, avg_scores, marker="o")
    plt.title("Average Score Trend Over Years")
    plt.xlabel("Release Year")
    plt.ylabel("Average Score")
    plt.tight_layout()

    score_trend_path = CHART_DIR / "score_trend.png"
    plt.savefig(score_trend_path)
    plt.close()

    # Part 3B: Stacked Bar Chart
    category_counts = data.pivot_table(
        index="release_year",
        columns="score_category",
        aggfunc="size",
        fill_value=0
    )

    ax = category_counts.plot(kind="bar", stacked=True)
    ax.set_title("Score Category Distribution per Year")
    ax.set_xlabel("Release Year")
    ax.set_ylabel("Number of Games")
    plt.xticks(rotation=45)
    plt.tight_layout()

    stacked_chart_path = CHART_DIR / "score_category_stacked.png"
    plt.savefig(stacked_chart_path)
    plt.close()

    # Part 3C: Histogram
    plt.figure()
    plt.hist(data["score"].dropna(), bins=20)
    plt.title("Score Distribution")
    plt.xlabel("Score")
    plt.ylabel("Frequency")
    plt.tight_layout()

    histogram_path = CHART_DIR / "score_distribution.png"
    plt.savefig(histogram_path)
    plt.close()

    # Part 5: Insights
    max_year = yearly_avg.idxmax()
    max_score = yearly_avg.max()

    if len(score_growth) > 0 and score_growth.mean() > 0:
        trend_message = "Scores are increasing on average over time."
    else:
        trend_message = "Scores are decreasing or fluctuating overall."

    editors_avg = data.groupby("editors_choice")["score"].mean()
    editors_comparison = {
        ("No" if int(choice) == 0 else "Yes"): round(float(avg), 2)
        for choice, avg in editors_avg.items()
        if pd.notna(choice)
    }

    if 1 in editors_avg.index and 0 in editors_avg.index:
        if editors_avg.loc[1] > editors_avg.loc[0]:
            editors_message = "Editors' Choice games generally have higher average scores."
        else:
            editors_message = "Editors' Choice games do not have a higher average score."
    else:
        editors_message = "Not enough Y/N Editors' Choice data to compare."

    return {
        "scenario": "Scenario 5 - Advanced Analysis + Multiple Graphs",
        "yearly_score_growth": [
            round(float(value), 2) for value in score_growth
        ],
        "year_with_highest_average_score": int(max_year),
        "highest_average_score": round(float(max_score), 2),
        "overall_score_trend": trend_message,
        "average_score_by_editors_choice": editors_comparison,
        "editors_choice_insight": editors_message,
        "charts_saved": [
            str(score_trend_path),
            str(stacked_chart_path),
            str(histogram_path)
        ]
    }


# ------------------------------------------------------------
# RUN SERVER
# ------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
