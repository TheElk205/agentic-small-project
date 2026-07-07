import asyncio
import httpx
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from deps import Deps
from tools import all_toolsets

from pydantic_ai.messages import ToolCallPart, ToolReturnPart


model = OpenAIChatModel(
    "qwen2.5:3b",
    provider=OpenAIProvider(base_url="http://localhost:11434/v1", api_key="ollama"),
)
agent = Agent(
    model,
    deps_type=Deps,
    instructions="Be concise. Use tools when needed.",
    toolsets=all_toolsets,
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

            result = await agent.run(
                user_input,
                deps=deps,
                message_history=history,
            )
            print(f"agent › {result.output}\n")
            history = result.all_messages() 
            # Print tool usage

            # for msg in result.all_messages():
            #     for part in msg.parts:
            #         if isinstance(part, ToolCallPart):
            #             print(f"→ called {part.tool_name}({part.args})")
            #         elif isinstance(part, ToolReturnPart):
            #             print(f"← {part.tool_name} returned {part.content!r}")


if __name__ == "__main__":
    asyncio.run(main())