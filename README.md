# agentic-small-project

This is a small project consisting of an agentic AI. It has various tools that it can use. It is interactive, so you can start it and it will give you its best answer and afterwards the toolchain calls it performed. 

Example conversation:
```
you › What is current tesla stock price in euro
agent › summary='The current Tesla stock price in euros is approximately €352.92.' confidence=1.0

Execution Time: 19.82 seconds
→ called get_stock_price({"symbol":"TSLA"})
→ called convert_currency({"amount":1,"base":"USD","quote":"EUR"})
← get_stock_price returned Quote(symbol='TSLA', price=403.55999755859375, currency='USD', previous_close=416.9895) [526ms]
← convert_currency returned Conversion(amount=1.0, base='USD', quote='EUR', rate=0.87452, converted=0.87, date='2026-07-07') [89ms]
→ called convert_currency({"amount":403.55999755859375,"base":"USD","quote":"EUR"})
← convert_currency returned Conversion(amount=403.55999755859375, base='USD', quote='EUR', rate=0.87452, converted=352.92, date='2026-07-07') [115ms]
→ called final_result({"confidence":1,"summary":"The current Tesla stock price in euros is approximately €352.92."})
← final_result returned 'Final result processed.' [1ms]
```

## Available Tools
We have the following tools available:

- Arithmetic basics (add, sub, mul, div)
- Web search using duck duck go
- Get current stock prices via unofficial yahoo finance API
- Convert curreny using data from frankfurt API

## Running it

### AI model
As a standard, we are using ollama with the model `qwen2.5:14b` but this can easily be changed by changing the model in the code.

### Running the Agent
We are using [uv](https://docs.astral.sh/uv/) for this project. In order to run it, simply call:
```
uv sync
uv run main.py
```

Then you can interactively chat with the model!
