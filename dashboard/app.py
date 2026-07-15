from flask import Flask, jsonify
from flask_cors import CORS

# Import the blueprints defined in the routes sub-package
from .routes import price_bp, changepoint_bp, events_bp

app = Flask(__name__)
CORS(app)  # allow cross-origin requests from a front-end

# Register the blueprints
app.register_blueprint(price_bp)
app.register_blueprint(changepoint_bp)
app.register_blueprint(events_bp)


@app.route("/ping", methods=["GET"])
def ping():
    """Simple health-check endpoint."""
    return jsonify({"status": "OK"})


if __name__ == "__main__":
    # Development mode
    app.run(debug=True, host="127.0.0.1", port=5000)
