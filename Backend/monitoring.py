import logging
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOG_FILE = LOG_DIR / "llm_usage.log"

logger = logging.getLogger("llm_monitoring")
logger.setLevel(logging.INFO)

if not logger.handlers:
    file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)


def calculate_cost(input_tokens: int, output_tokens: int):
    """
    Calculate estimated cost in USD.

    Rates must be configured as USD per million tokens.
    Returns None if rates are not configured.
    """

    input_rate = os.getenv("GEMINI_INPUT_USD_PER_MILLION")
    output_rate = os.getenv("GEMINI_OUTPUT_USD_PER_MILLION")

    if input_rate is None or output_rate is None:
        return None

    try:
        input_rate = float(input_rate)
        output_rate = float(output_rate)
    except ValueError:
        logger.warning("Invalid Gemini pricing configuration")
        return None

    input_cost = (input_tokens / 1_000_000) * input_rate
    output_cost = (output_tokens / 1_000_000) * output_rate

    return input_cost + output_cost


def log_llm_usage(
    operation: str,
    model_name: str,
    latency: float,
    usage_metadata: dict | None,
):
    """Log latency, token usage, and estimated API cost."""

    usage_metadata = usage_metadata or {}

    input_tokens = usage_metadata.get("input_tokens")
    output_tokens = usage_metadata.get("output_tokens")
    total_tokens = usage_metadata.get("total_tokens")

    if input_tokens is None or output_tokens is None:
        cost = None
    else:
        cost = calculate_cost(input_tokens, output_tokens)

    cost_text = (
        f"${cost:.8f}"
        if cost is not None
        else "not_configured"
    )

    logger.info(
        "operation=%s | model=%s | latency_seconds=%.3f | "
        "input_tokens=%s | output_tokens=%s | total_tokens=%s | "
        "estimated_cost_usd=%s",
        operation,
        model_name,
        latency,
        input_tokens if input_tokens is not None else "unavailable",
        output_tokens if output_tokens is not None else "unavailable",
        total_tokens if total_tokens is not None else "unavailable",
        cost_text,
    )