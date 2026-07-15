"""Blueprint: /api/prices — Historical Brent oil price data."""
from flask import Blueprint, jsonify, request
from dashboard.utils.data_loader import load_price_df

price_bp = Blueprint("price", __name__, url_prefix="/api/prices")


@price_bp.route("", methods=["GET"])
def get_prices():
    """
    Return historical price data as JSON.

    Optional query parameters
    -------------------------
    start : str   ISO date — filter rows >= this date
    end   : str   ISO date — filter rows <= this date
    """
    df = load_price_df()

    start = request.args.get("start")
    end = request.args.get("end")

    if start:
        df = df[df["Date"] >= start]
    if end:
        df = df[df["Date"] <= end]

    # Convert to list of dicts for JSON serialisation
    records = df.to_dict(orient="records")
    # datetime → ISO string
    for r in records:
        r["Date"] = r["Date"].isoformat()

    return jsonify({"count": len(records), "data": records})
