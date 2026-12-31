PRICING = {
    "qwen/qwen3.8-27b": {"input": 0.80, "output": 4.00},
    "gemini-embedding-2": {"input": 0.20, "output": 0.00},
}


def calculate_cost_usd(
    model: str,
    prompt_tokens: int = 0,
    completion_tokens: int = 0,
) -> float:
    rates = PRICING.get(model)
    if not rates:
        return 0.0

    input_cost = (prompt_tokens / 1_000_000) * rates["input"]
    output_cost = (completion_tokens / 1_000_000) * rates["output"]
    return round(input_cost + output_cost, 8)