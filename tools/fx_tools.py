from pydantic import BaseModel, Field
from pydantic_ai import FunctionToolset, ModelRetry, RunContext
from deps import Deps

fx_toolset = FunctionToolset[Deps]()

FRANKFURTER_URL = "https://api.frankfurter.dev/v2/rates"

class Conversion(BaseModel):
    amount: float = Field(description="Original amount")
    base: str = Field(description="Source currency (ISO 4217)")
    quote: str = Field(description="Target currency (ISO 4217)")
    rate: float = Field(description="Exchange rate base→quote")
    converted: float = Field(description="Amount expressed in the target currency")
    date: str = Field(description="Date the rate is valid for")


@fx_toolset.tool
async def convert_currency(
    ctx: RunContext[Deps],
    amount: float,
    base: str = "EUR",
    quote: str = "USD",
) -> Conversion:
    """Convert an amount between two currencies using ECB reference rates.

    Args:
        amount: How much to convert.
        base: Source currency as a 3-letter ISO code (e.g. EUR, USD, GBP).
        quote: Target currency as a 3-letter ISO code.
    """
    base, quote = base.upper(), quote.upper()

    resp = await ctx.deps.http.get(
        FRANKFURTER_URL,
        params={"base": base},
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()

    # API returns a list of {date, base, quote, rate}; find the matching pair.
    match = next((r for r in data if r["quote"] == quote), None)
    if match is None:
        raise ModelRetry(
            f"No rate found for {base}->{quote}. "
            "Check that both are valid ISO currency codes."
        )

    rate = match["rate"]
    return Conversion(
        amount=amount,
        base=base,
        quote=quote,
        rate=rate,
        converted=round(amount * rate, 2),
        date=match["date"],
    )