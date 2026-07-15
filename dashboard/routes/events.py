"""Blueprint: /api/events — Major geopolitical / macroeconomic events."""
from flask import Blueprint, jsonify, request
from dashboard.utils.data_loader import load_events_df

events_bp = Blueprint("events", __name__, url_prefix="/api/events")


@events_bp.route("", methods=["GET"])
def get_events():
    """
    Return the events list as JSON.

    Optional query parameters
    -------------------------
    category : str   Filter by event category
    start    : str   ISO date — events on or after this date
    end      : str   ISO date — events on or before this date
    """
    df = load_events_df()

    category = request.args.get("category")
    start = request.args.get("start")
    end = request.args.get("end")

    if category:
        df = df[df["category"].str.lower() == category.lower()]
    if start:
        df = df[df["date"] >= start]
    if end:
        df = df[df["date"] <= end]

    records = df.to_dict(orient="records")
    for r in records:
        r["date"] = r["date"].isoformat()

    return jsonify({"count": len(records), "data": records})
