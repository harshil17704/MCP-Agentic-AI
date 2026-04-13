import logging
from typing import Any, Dict, List, Optional, Tuple

import httpx

from backend.app.agent_framework.agents.base_agent import BaseAgent
from backend.app.agent_framework.tools.result_processor import ToolResultProcessor
from backend.app.agent_framework.tools.tool_executor import ToolExecutionEngine
from backend.app.agent_framework.tools.tool_selector import ToolSelectionEngine
from backend.app.core.config import settings
from backend.app.core.llm.gemini_client import GeminiClient


logger = logging.getLogger(__name__)


class ResearchAgent(BaseAgent):
    """
    Agent for web-research oriented requests.
    """

    def __init__(
        self,
        llm_client: GeminiClient | None = None,
        tool_selector: ToolSelectionEngine | None = None,
        tool_executor: ToolExecutionEngine | None = None,
        tool_result_processor: ToolResultProcessor | None = None,
    ) -> None:
        """
        Initialize Research agent.

        Args:
            llm_client (optional): Optional LLM client instance.
        """
        super().__init__(
            name="research_agent",
            description="Handles web search and concise research summaries.",
            supported_tasks=[
                "research",
                "search",
                "latest",
                "news",
                "find",
                "look up",
                "web",
            ],
            llm_client=llm_client,
            tool_selector=tool_selector,
            tool_executor=tool_executor,
            tool_result_processor=tool_result_processor,
        )

    async def _search_tavily(
        self,
        query: str,
        max_results: int = 5,
    ) -> Tuple[List[Dict[str, str]], Optional[Dict[str, Any]]]:
        """
        Fetch search snippets using Tavily Search API.

        Args:
            query (str): Search query.
            max_results (int): Maximum number of results.

        Returns:
            Tuple[List[Dict[str, str]], Optional[Dict[str, Any]]]: Search results and optional error metadata.
        """
        if not settings.TAVILY_API_KEY:
            print("[ResearchAgent] Tavily API key is missing.")
            return [], {
                "error_type": "missing_api_key",
                "provider": "tavily",
                "status_code": None,
                "detail": "TAVILY_API_KEY is not configured.",
            }

        payload = {
            "api_key": settings.TAVILY_API_KEY,
            "query": query,
            "search_depth": settings.TAVILY_SEARCH_DEPTH,
            "max_results": max_results,
            "include_answer": False,
            "include_raw_content": False,
        }
        print(
            f"[ResearchAgent] Tavily request payload: query='{query}', "
            f"search_depth='{settings.TAVILY_SEARCH_DEPTH}', max_results={max_results}"
        )

        try:
            async with httpx.AsyncClient(timeout=12.0) as client:
                response = await client.post(
                    "https://api.tavily.com/search",
                    json=payload,
                )
                response.raise_for_status()
                body = response.json()
                print(
                    f"[ResearchAgent] Tavily HTTP status={response.status_code}, "
                    f"raw_result_count={len(body.get('results', []))}"
                )
        except httpx.HTTPStatusError as exc:
            logger.exception("Tavily returned non-success status for query=%s", query)
            print(f"[ResearchAgent] Tavily HTTP status error: {exc}")
            return [], {
                "error_type": "http_status_error",
                "provider": "tavily",
                "status_code": exc.response.status_code,
                "detail": str(exc),
            }
        except httpx.RequestError as exc:
            logger.exception("Tavily request failed for query=%s", query)
            print(f"[ResearchAgent] Tavily request/network error: {exc}")
            return [], {
                "error_type": "network_error",
                "provider": "tavily",
                "status_code": None,
                "detail": str(exc),
            }
        except Exception as exc:
            logger.exception("Unexpected Tavily failure for query=%s", query)
            print(f"[ResearchAgent] Tavily unexpected error: {exc}")
            return [], {
                "error_type": "unexpected_error",
                "provider": "tavily",
                "status_code": None,
                "detail": str(exc),
            }

        results: List[Dict[str, str]] = []
        for item in body.get("results", []):
            content = item.get("content", "")
            title = item.get("title", "") or content[:80]
            url = item.get("url", "")

            if content or title:
                results.append(
                    {
                        "title": title,
                        "snippet": content,
                        "url": url,
                    }
                )

        if not results:
            print("[ResearchAgent] Tavily returned empty usable snippets.")
            return [], {
                "error_type": "empty_results",
                "provider": "tavily",
                "status_code": 200,
                "detail": "Tavily returned no usable snippets.",
            }

        print(f"[ResearchAgent] Tavily parsed results count={len(results[:max_results])}")
        return results[:max_results], None

    async def _search_web(
        self,
        query: str,
        max_results: int = 5,
    ) -> Tuple[List[Dict[str, str]], Optional[Dict[str, Any]]]:
        """
        Fetch search snippets using Tavily only.

        Args:
            query (str): Search query.
            max_results (int): Maximum number of results.

        Returns:
            Tuple[List[Dict[str, str]], Optional[Dict[str, Any]]]: Search results and optional error metadata.
        """
        tavily_results, tavily_error = await self._search_tavily(
            query=query,
            max_results=max_results,
        )
        if tavily_results:
            return tavily_results, None

        return [], tavily_error

    async def handle(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle research query with search and summary.

        Args:
            query (str): User query.
            context (Dict[str, Any]): Extra context.

        Returns:
            Dict[str, Any]: Response payload.
        """
        supplied_results = context.get("web_results")
        tools_used = []
        if context.get("stm_messages") or context.get("ltm_memories"):
            tools_used.append("memory")
        tooling = await self.run_tool_pipeline(query=query, context=context)
        tool_context_block = tooling.get("tool_context_block", "")
        selected_tools = tooling.get("tooling_metadata", {}).get("selected_tools", [])
        for item in selected_tools:
            if item not in tools_used:
                tools_used.append(item)
        tool_results = tooling.get("tooling_metadata", {}).get("tool_results", [])
        tool_web_results = None
        if isinstance(tool_results, list):
            for item in tool_results:
                if (
                    isinstance(item, dict)
                    and item.get("tool") == "web_search"
                    and item.get("success")
                ):
                    output = item.get("output", {})
                    if isinstance(output, dict) and isinstance(output.get("results"), list):
                        tool_web_results = output.get("results")
                        break

        if supplied_results is not None:
            tools_used.append("web_results_context")
        elif tool_web_results is not None:
            tools_used.append("tool_web_search")
        else:
            tools_used.append("tavily_search")
        if isinstance(supplied_results, list):
            results = supplied_results
            search_error = None
            print(f"[ResearchAgent] Using supplied web_results count={len(results)}")
        elif isinstance(tool_web_results, list):
            results = tool_web_results
            search_error = None
            print(f"[ResearchAgent] Using MCP tool web_search results count={len(results)}")
        else:
            results, search_error = await self._search_web(query=query)
            print(
                f"[ResearchAgent] Tavily search completed. "
                f"results_count={len(results)}, search_error={search_error}"
            )

        if results:
            snippets = "\n".join(
                f"- {item.get('title', 'Result')}: {item.get('snippet', '')}"
                for item in results
            )
            context_block = self.build_context_block(context=context)
            prompt = (
                "System Role: You are ResearchAgent.\n"
                "Constraints: Summarize evidence, avoid unsupported claims, "
                "and mention uncertainty where needed.\n\n"
            )
            if context_block:
                prompt += f"{context_block}\n\n"
            if tool_context_block:
                prompt += f"{tool_context_block}\n\n"
            prompt += (
                f"User Query: {query}\n\n"
                f"Snippets:\n{snippets}"
            )
            try:
                response_text = await self.generate_llm_response(prompt)
            except Exception:
                response_text = (
                    "I could not synthesize the research snippets due to an internal error."
                )
        else:
            if search_error and search_error.get("error_type") in {
                "empty_results",
            }:
                response_text = (
                    "No relevant snippets were returned for this query by Tavily. "
                    "Try a more specific query or provide source links in context."
                )
            else:
                response_text = (
                    "Tavily search failed due to a network/API issue. "
                    "Please verify backend internet access or provide source links in context."
                )

        return {
            "agent": self.name,
            "response": self.format_agent_output(response_text),
            "metadata": {
                "type": "research",
                "result_count": len(results),
                "sources": [item.get("url", "") for item in results if item.get("url")],
                "search_error": search_error,
                "tools_used": tools_used,
                "tooling": tooling.get("tooling_metadata", {}),
            },
        }
