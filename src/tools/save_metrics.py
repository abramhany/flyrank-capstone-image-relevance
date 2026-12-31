from sqlalchemy.orm import Session
from database.models import Metrics
from database.session import engine

def save_metrics_to_db(
    call_type: str,
    prompt_tokens: int,
    completion_tokens: int,
    latency_ms: int,
    cost_usd: float,
) -> None:
    """Saves a single API call's metrics row into the standalone `metrics` table."""
    with Session(engine) as session:
        try:
            metric_row = Metrics(
                call_type=call_type,
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                latency_ms=latency_ms,
                cost_usd=cost_usd,
            )
            session.add(metric_row)
            session.commit()
        except Exception as e:
            session.rollback()
            print(f"Failed to save metrics to DB: {e}")
