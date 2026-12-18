# ADR 0001: Package Manager and Repository Structure

- **Date:** 2026-12-18
- **Status:** Accepted

## Context
We are building the Contract Intelligence Engine on an 8 GB RAM Windows laptop with the goal of deploying it as a Dockerized API and web app in Milestone 6.

## Decision
1. Use **`uv`** with `pyproject.toml` and `uv.lock` for dependency and Python version management.
2. Use a **`src/` layout** (`src/contract_engine/`) with `pydantic-settings` for configuration, `pytest` for testing, and `ruff` for linting/formatting.

## Why
- `uv` provisions a deterministic Python 3.12 environment and lockfile that behaves identically across Windows dev and Linux Docker containers, while installing 10–100x faster than `pip`.
- The `src/` layout prevents accidental imports from the project root during testing and mirrors standard production Python packaging.
