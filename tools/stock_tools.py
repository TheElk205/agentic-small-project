import asyncio
import yfinance as yf
from pydantic import BaseModel, Field
from pydantic_ai import FunctionToolset, ModelRetry

stock_toolset = FunctionToolset()


class Quote(BaseModel):
    symbol: str
    price: float = Field(description="Most recent price")
    currency: str
    previous_close: float | None = None


@stock_toolset.tool_plain
async def get_stock_price(symbol: str) -> Quote:
    """Get the latest price for a stock ticker (e.g. AAPL, MSFT, SAP.DE)."""
    symbol = symbol.upper()

    def _fetch() -> Quote:
        try:
            fi = yf.Ticker(symbol).fast_info
        except Exception as e:
            raise ModelRetry(f"Could not fetch stock price for '{symbol}'. Error: {e}. Try again later or abort.")
        if fi.last_price is None:
            raise ModelRetry(f"No price found for '{symbol}'. Check the ticker symbol.")
        return Quote(
            symbol=symbol,
            price=fi.last_price,
            currency=fi.currency or "USD",
            previous_close=fi.previous_close,
        )

    # yfinance is blocking → run in a thread so the event loop stays free
    return await asyncio.to_thread(_fetch)