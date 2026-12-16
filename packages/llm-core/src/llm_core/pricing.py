from .types import Usage

# Price in USD per 1 million tokens: (input, output).
# Fill in from the official pricing pages. Do not make up numbers.
Prices = dict[str, tuple[float, float]]


def cost_usd(model_id: str, usage: Usage, prices: Prices) -> float:
    if model_id not in prices:
        raise ValueError(f"No price configured for {model_id!r}")
    price_in, price_out = prices[model_id]
    return (usage.input_tokens * price_in + usage.output_tokens * price_out) / 1_000_000
