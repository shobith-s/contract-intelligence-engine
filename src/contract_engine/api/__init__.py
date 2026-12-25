"""FastAPI web service for the Contract Intelligence Engine."""

from contract_engine.api.app import app, create_app

__all__ = ["app", "create_app"]
