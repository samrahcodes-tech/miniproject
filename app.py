from __future__ import annotations

import math

from flask import Flask, render_template, request
import numpy as np
from sklearn.ensemble import RandomForestRegressor


app = Flask(__name__)

FEATURES = (
    "attendance",
    "study_hours",
    "previous_score",
    "assignment_completion",
    "sleep_hours",
)

FIELD_LIMITS = {
    "attendance": (0, 100),
    "study_hours": (0, 12),
    "previous_score": (0, 100),
    "assignment_completion": (0, 100),
    "sleep_hours": (0, 16),
}


def build_demo_model() -> RandomForestRegressor:
    """Train a small demo model on generated data; replace with real records for deployment."""
    rng = np.random.default_rng(42)
    sample_count = 2400
    attendance = rng.uniform(35, 100, sample_count)
    study_hours = rng.uniform(0, 12, sample_count)
    previous_score = rng.uniform(20, 100, sample_count)
    assignment_completion = rng.uniform(25, 100, sample_count)
    sleep_hours = rng.uniform(3, 12, sample_count)

    sleep_effect = np.clip(10 - np.abs(sleep_hours - 8) * 1.5, 0, 10)
    scores = (
        2.5
        + previous_score * 0.34
        + attendance * 0.18
        + assignment_completion * 0.20
        + study_hours * 1.35
        + sleep_effect
        + rng.normal(0, 5, sample_count)
    )
    scores = np.clip(scores, 0, 100)

    training_data = np.column_stack(
        (
            attendance,
            study_hours,
            previous_score,
            assignment_completion,
            sleep_hours,
        )
    )
    model = RandomForestRegressor(
        n_estimators=100,
        max_depth=12,
        min_samples_leaf=3,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(training_data, scores)
    return model


model = build_demo_model()


def validate_form(form):
    values = {}
    errors = {}
    for field in FEATURES:
        raw_value = form.get(field, "").strip()
        label = field.replace("_", " ").title()
        try:
            value = float(raw_value)
        except ValueError:
            errors[field] = f"Enter a valid number for {label.lower()}."
            continue

        minimum, maximum = FIELD_LIMITS[field]
        if not minimum <= value <= maximum:
            errors[field] = f"{label} must be between {minimum} and {maximum}."
            continue
        values[field] = value
    return values, errors


def make_recommendations(values, score):
    recommendations = []
    if values["attendance"] < 80:
        recommendations.append("Attend more classes consistently to keep up with lessons.")
    if values["study_hours"] < 2:
        recommendations.append("Try a regular study routine, starting with 1–2 focused hours a day.")
    if values["assignment_completion"] < 75:
        recommendations.append("Complete and submit assignments on time to strengthen understanding.")
    if values["previous_score"] < 60:
        recommendations.append("Review previous assessments and ask a teacher about topics to revisit.")
    if values["sleep_hours"] < 7:
        recommendations.append("A consistent sleep routine can support focus and learning.")
    if not recommendations:
        recommendations.append("Keep your current habits steady and continue checking in on your progress.")
    if score < 60:
        recommendations.insert(0, "Consider making a weekly support plan with a teacher or advisor.")
    return recommendations[:4]


def make_insights(values):
    limits = {
        "attendance": 100,
        "study_hours": 12,
        "previous_score": 100,
        "assignment_completion": 100,
        "sleep_hours": 16,
    }
    labels = {
        "attendance": "Class attendance",
        "study_hours": "Study time",
        "previous_score": "Previous score",
        "assignment_completion": "Assignments completed",
        "sleep_hours": "Sleep per night",
    }
    units = {
        "attendance": "%",
        "study_hours": "hrs / day",
        "previous_score": "%",
        "assignment_completion": "%",
        "sleep_hours": "hrs",
    }
    chart_labels = {
        "attendance": "Attendance",
        "study_hours": "Study time",
        "previous_score": "Previous score",
        "assignment_completion": "Assignments",
        "sleep_hours": "Sleep",
    }
    metrics = [
        {
            "label": labels[field],
            "chart_label": chart_labels[field],
            "value": values[field],
            "display": f"{values[field]:g}{units[field]}",
            "bar": round(values[field] / limits[field] * 100),
        }
        for field in FEATURES
    ]
    radar_vertices = []
    for index, metric in enumerate(metrics):
        angle = -math.pi / 2 + (2 * math.pi * index / len(metrics))
        radius = 72 * metric["bar"] / 100
        radar_vertices.append(
            {
                "x": round(120 + radius * math.cos(angle), 1),
                "y": round(100 + radius * math.sin(angle), 1),
            }
        )
    radar_points = " ".join(
        f'{point["x"]},{point["y"]}' for point in radar_vertices
    )

    observations = []
    if values["attendance"] < 80:
        observations.append(
            "Your attendance entry is below this demo's 80% check-in point. "
            "If you missed lessons, ask how to catch up on key topics."
        )
    else:
        observations.append(
            "Your attendance entry is 80% or higher. Keep using a class routine "
            "that works for you."
        )
    if values["study_hours"] < 2:
        observations.append(
            "You entered under 2 study hours per day. You could try one short, "
            "focused block and adjust it to fit your schedule."
        )
    else:
        observations.append(
            "You entered 2 or more study hours per day. Remember to include "
            "breaks and keep the pace manageable."
        )
    if values["assignment_completion"] < 75:
        observations.append(
            "You entered under 75% assignment completion. Breaking one pending "
            "task into smaller steps may make it easier to begin."
        )
    else:
        observations.append(
            "You entered 75% or higher assignment completion. Keep tracking "
            "deadlines in a way that suits you."
        )
    if values["previous_score"] < 60:
        observations.append(
            "Your previous score entry is below 60%. Reviewing feedback and "
            "choosing one topic to revisit can be a useful next step."
        )
    else:
        observations.append(
            "Your previous score entry is 60% or higher. Use any feedback to "
            "decide what to practice next."
        )
    if values["sleep_hours"] < 7:
        observations.append(
            "You entered under 7 hours of sleep. If sleep is difficult or "
            "affecting your day, consider talking with a trusted adult."
        )
    else:
        observations.append(
            "You entered 7 or more hours of sleep. Keep making room for rest "
            "as part of your routine."
        )
    return metrics, observations, radar_points, radar_vertices


@app.get("/")
def home():
    return render_template("index.html", result=None, errors={}, form_values={})


@app.get("/study-guide")
def study_guide():
    return render_template("study_guide.html")


@app.get("/weekly-plan")
def weekly_plan():
    return render_template("weekly_plan.html")


@app.get("/wellbeing")
def wellbeing():
    return render_template("wellbeing.html")


@app.get("/focus")
def focus_studio():
    return render_template("focus_studio.html")


@app.post("/predict")
def predict():
    values, errors = validate_form(request.form)
    if errors:
        return (
            render_template(
                "index.html",
                result=None,
                errors=errors,
                form_values=request.form,
            ),
            400,
        )

    input_row = [[values[field] for field in FEATURES]]
    predicted_score = round(float(model.predict(input_row)[0]))
    predicted_score = max(0, min(100, predicted_score))
    if predicted_score >= 85:
        band = "Excellent"
    elif predicted_score >= 70:
        band = "On track"
    elif predicted_score >= 50:
        band = "Needs focus"
    else:
        band = "At risk"

    result = {
        "score": predicted_score,
        "band": band,
        "recommendations": make_recommendations(values, predicted_score),
    }
    score_change = round(predicted_score - values["previous_score"], 1)
    result["score_change"] = score_change
    result["trend"] = (
        "increase" if score_change > 0 else "decrease" if score_change < 0 else "steady"
    )
    result["trend_label"] = (
        "Estimated increase"
        if score_change > 0
        else "Estimated decrease"
        if score_change < 0
        else "No estimated change"
    )
    result["trend_previous_y"] = round(132 - values["previous_score"] * 1.1, 1)
    result["trend_estimate_y"] = round(132 - predicted_score * 1.1, 1)
    (
        result["metrics"],
        result["observations"],
        result["radar_points"],
        result["radar_vertices"],
    ) = make_insights(values)
    return render_template("index.html", result=result, errors={}, form_values=request.form)


if __name__ == "__main__":
    app.run(debug=True)
