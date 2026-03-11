    # System Specification: Market Data & Announcement System

## 1. Core Guidelines
- **Paradigm**: Functional Programming (Pure functions, logic-heavy).
- **Environment**: Managed via `uv`. Use `pydantic` for data validation.
- **Process**: SDD (Spec First) -> TDD (Test Driven Implementation).
- **Persistence**: SQLAlchemy 2.0 (Core/ORM Hybrid). Migration via Alembic.

## 2. Storage Schema (SQLite + SQLAlchemy)
- **`market_data`**: OHLCV 1m intervals. (Symbol, Timestamp) Unique Index.
- **`daily_market_data`**: OHLCV 1d intervals. (Symbol, Timestamp) Unique Index.
- **`company_announcement`**: SEC Accession Number (Unique), Publish Time (DateTime), AI Notes (Text/JSON).

## 3. Operational Logic
- **Conflict Strategy**: **Upsert**. If (Symbol, Timestamp) exists, update price fields with latest API data to ensure consistency.
- **Validation**: Use Pydantic models to validate incoming record formats before DB processing.
- **Gap Filling**: Auto-detect `max(timestamp)` and resume from the next period.
- **Performance**: Support asynchronous fetching for multi-symbol synchronization.

