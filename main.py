import asyncio
import httpx
from pydantic import BaseModel, Field
from pydantic_ai import Agent, UnexpectedModelBehavior, UsageLimitExceeded
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from deps import Deps
from tools import all_toolsets
import subprocess
from pydantic_ai.messages import ToolCallPart, ToolReturnPart

OLLAMA_URL = "http://localhost:11434"
OLLAMA_MODEL = "qwen2.5:14b"

def ensure_ollama_model(model_name: str) -> None:
    """Pull the model via `ollama pull` if it isn't already local."""
    resp = httpx.get(f"{OLLAMA_URL}/api/tags", timeout=5)
    resp.raise_for_status()
    local = {m["name"] for m in resp.json().get("models", [])}

    # Ollama stores names with a tag; add ':latest' if the user omitted one
    wanted = model_name if ":" in model_name else f"{model_name}:latest"
    if wanted in local:
        return

    print(f"Model '{model_name}' not found locally — pulling…")
    subprocess.run(["ollama", "pull", model_name], check=True)
    print("Done.\n")

ensure_ollama_model(OLLAMA_MODEL)
model = OpenAIChatModel(
    OLLAMA_MODEL,
    provider=OpenAIProvider(base_url=f"{OLLAMA_URL}/v1", api_key="ollama"),
)

class Answer(BaseModel):
    summary: str = Field(description="Short natural-language answer")
    confidence: float = Field(ge=0, le=1, description="0-1 confidence")
    
agent = Agent(
    model,
    deps_type=Deps,
    output_type=Answer,
    instructions="Be concise. Use tools when needed.",
    toolsets=all_toolsets,
    retries=100
)

async def main() -> None:
    async with httpx.AsyncClient() as http:
        deps = Deps(http=http, user_id=42)
        history = []  # carries context between turns

        print("Chat with the agent (Ctrl-D or 'exit' to quit).\n")
        while True:
            try:
                user_input = input("you › ").strip()
            except EOFError:
                print()
                break
            if user_input.lower() in {"exit", "quit"}:
                break
            if not user_input:
                continue
            
            try:
                start_time = asyncio.get_event_loop().time()
                result = await agent.run(
                    user_input,
                    deps=deps,
                    message_history=history,
                )
                print(f"agent › {result.output}\n")
                end_time = asyncio.get_event_loop().time()
                print(f"Execution Time: {end_time - start_time:.2f} seconds")
                history = result.all_messages() 
                # Print tool usage

                call_times = {}

                for msg in result.new_messages():
                    ts = getattr(msg, "timestamp", None)
                    for part in msg.parts:
                        if isinstance(part, ToolCallPart):
                            call_times[part.tool_call_id] = ts
                            print(f"→ called {part.tool_name}({part.args})")
                        elif isinstance(part, ToolReturnPart):
                            start = call_times.get(part.tool_call_id)
                            elapsed = ""
                            if start and part.timestamp:
                                dt = (part.timestamp - start).total_seconds() * 1000
                                elapsed = f" [{dt:.0f}ms]"
                            print(f"← {part.tool_name} returned {part.content!r}{elapsed}")
            except UsageLimitExceeded:
                print("agent › (stopped: too many tool calls this turn)\n")
                continue
            except UnexpectedModelBehavior as e:
                print(f"agent › (model error: {e})\n")
                continue
            except httpx.HTTPError as e:
                print(f"agent › (network/tool error: {e})\n")
                continue
            except KeyboardInterrupt:
                raise  # let Ctrl-C actually exit
            except Exception as e:
                print(f"agent › (unexpected error: {type(e).__name__}: {e})\n")
                continue

if __name__ == "__main__":
    asyncio.run(main())