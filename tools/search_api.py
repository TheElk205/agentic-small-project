import argparse
from typing import Any
from ddgs import DDGS
from pydantic_ai import FunctionToolset, ModelRetry

search_toolset = FunctionToolset()

@search_toolset.tool_plain
def live_search(query: str, max_results: int = 10, timelimit: Any =None):
    """
    Live web search using DDGS.

    timelimit options:
    d = day
    w = week
    m = month
    y = year
    None = no time limit
    """

    with DDGS(timeout=10) as ddgs:
        try:
            results = ddgs.text(
                query,
                region="wt-wt",
                safesearch="moderate",
                timelimit=timelimit,
                max_results=max_results,
            )
        except Exception as e:
            raise ModelRetry(
            f"Could not search for: {query}. Error: {e}. "
            "Try again later or abort."
        )

    return list(results)


def print_results(results):
    if not results:
        print("No search results found.")
        return

    print("\nLive Search Results")
    print("=" * 50)

    for index, result in enumerate(results, start=1):
        title = result.get("title", "No title")
        url = result.get("href", "")
        snippet = result.get("body", "")

        print(f"\n{index}. {title}")

        if snippet:
            print(f"   {snippet}")

        if url:
            print(f"   URL: {url}")


def main():
    parser = argparse.ArgumentParser(
        description="Live web search using DDGS."
    )

    parser.add_argument(
        "query",
        nargs="+",
        help="Search query, for example: latest AI news"
    )

    parser.add_argument(
        "--max-results",
        type=int,
        default=10,
        help="Maximum number of results to show."
    )

    parser.add_argument(
        "--recent",
        choices=["d", "w", "m", "y"],
        default=None,
        help="Limit results by time: d=day, w=week, m=month, y=year."
    )

    args = parser.parse_args()

    query = " ".join(args.query)

    print(f"Search query: {query}")

    try:
        results = live_search(
            query=query,
            max_results=args.max_results,
            timelimit=args.recent
        )

        print_results(results)

    except Exception as error:
        print(f"Search error: {error}")


if __name__ == "__main__":
    main()