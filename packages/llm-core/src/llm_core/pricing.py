from .types import Usage

# Preço em USD por 1 milhão de tokens: (entrada, saída).
# Preencha com os valores das páginas oficiais de preço. Não invente números.
Prices = dict[str, tuple[float, float]]


def cost_usd(model_id: str, usage: Usage, prices: Prices) -> float:
    if model_id not in prices:
        raise ValueError(f"Preço não configurado para {model_id!r}")
    price_in, price_out = prices[model_id]
    return (usage.input_tokens * price_in + usage.output_tokens * price_out) / 1_000_000
