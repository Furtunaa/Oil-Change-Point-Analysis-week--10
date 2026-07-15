"""Re-export all blueprints so app.py can do: from .routes import ..."""
from .price import price_bp
from .changepoint import changepoint_bp
from .events import events_bp

__all__ = ["price_bp", "changepoint_bp", "events_bp"]
