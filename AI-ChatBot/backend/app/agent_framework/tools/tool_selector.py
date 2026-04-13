from __future__ import annotations

import json
import logging
import re
from typing import Any, Dict, List

from backend.app.agent_framework.tools.mcp_client import MCPClient
from backend.app.agent_framework.tools.tool_models import ToolSelectionPlan
from backend.app.core.llm.gemini_client import GeminiClient


logger = logging.getLogger(__name__)


class ToolSelectionEngine:
    """Hybrid rule-based + LLM-based tool selection engine."""

    RULES_BY_TOOL: Dict[str, List[str]] = {
        "web_search": ["search", "latest", "news", "find", "look up", "web"],
        "scraper": ["scrape", "extract from", "crawl", "website"],
        "summarizer": ["summarize", "summary", "brief", "tldr"],
        "code_executor": ["run code", "execute", "output of code"],
        "linter": ["lint", "style", "quality", "pep8", "smell"],
        "csv_parser": ["csv", "spreadsheet", "tabular", "parse data"],
        "dataframe_query": ["filter", "group", "aggregate", "dataframe", "query data"],
        "pdf_parser": ["pdf", "extract document", "read document"],
        "semantic_search": ["semantic", "relevant chunk", "from file", "in document"],
        "ocr": ["ocr", "read text", "extract text", "image text"],
        "caption_generator": ["caption", "describe image", "what is in image"],
        "memory_lookup": ["remember", "earlier", "previous", "memory", "history"],
    }

    def __init__(self, mcp_client: MCPClient, llm_client: GeminiClient | None = None) -> None:
        self.mcp_client = mcp_client
        self.llm_client = llm_client

    async def select(
        self,
        agent_name: str,
        query: str,
        context: Dict[str, Any],
    ) -> ToolSelectionPlan:
        """Select tools for a request using hybrid strategy."""
        available_definitions = self.mcp_client.discover_tools(agent_name)
        available_tools = [item.name for item in available_definitions]

        if not available_tools:
            return ToolSelectionPlan()

        rule_plan = self._rule_based_selection(query=query, available_tools=available_tools)
        if rule_plan.tools:
            return rule_plan

        llm_plan = await self._llm_based_selection(
            query=query,
            context=context,
            available_tools=available_tools,
        )
        return llm_plan

    def _rule_based_selection(self, query: str, available_tools: List[str]) -> ToolSelectionPlan:
        lowered = (query or "").lower()
        selected: List[str] = []

        for tool_name in available_tools:
            keywords = self.RULES_BY_TOOL.get(tool_name, [])
            if any(keyword in lowered for keyword in keywords):
                selected.append(tool_name)

        execution_type = "sequential"
        if len(selected) > 1 and any(term in lowered for term in ["parallel", "simultaneous", "at once"]):
            execution_type = "parallel"

        return ToolSelectionPlan(
            tools=selected[:5],
            execution_type=execution_type,
            source="rule" if selected else "none",
            reasoning="keyword_match" if selected else "no_rule_match",
        )

    async def _llm_based_selection(
        self,
        query: str,
        context: Dict[str, Any],
        available_tools: List[str],
    ) -> ToolSelectionPlan:
        if not self.llm_client:
            return ToolSelectionPlan()

        serialized_context = self._compact_context(context)
        prompt = (
            "You are a tool planner for a multi-agent system. "
            "Select only tools that are necessary to answer the user query.\n\n"
            f"Available tools: {available_tools}\n"
            f"User query: {query}\n"
            f"Context summary: {serialized_context}\n\n"
            "Return ONLY valid JSON with shape: "
            '{"tools": ["tool_name"], "execution_type": "sequential"}. '
            "execution_type must be sequential or parallel."
        )

        try:
            response = self.llm_client.client.models.generate_content(
                model=self.llm_client.model,
                contents=prompt,
            )
            text = (getattr(response, "text", "") or "").strip()
        except Exception:
            logger.exception("LLM tool-selection failed")
            return ToolSelectionPlan()

        parsed = self._extract_json_object(text)
        if not parsed:
            return ToolSelectionPlan()

        tools = [
            str(name)
            for name in parsed.get("tools", [])
            if str(name) in available_tools
        ]
        execution_type = str(parsed.get("execution_type", "sequential")).lower()
        if execution_type not in {"sequential", "parallel"}:
            execution_type = "sequential"

        return ToolSelectionPlan(
            tools=tools[:5],
            execution_type=execution_type,
            source="llm" if tools else "none",
            reasoning="llm_planner" if tools else "llm_returned_empty",
        )

    def _extract_json_object(self, text: str) -> Dict[str, Any]:
        if not text:
            return {}

        try:
            parsed = json.loads(text)
            if isinstance(parsed, dict):
                return parsed
        except Exception:
            pass

        match = re.search(r"\{[\s\S]*\}", text)
        if not match:
            return {}

        try:
            parsed = json.loads(match.group(0))
            return parsed if isinstance(parsed, dict) else {}
        except Exception:
            return {}

    def _compact_context(self, context: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(context, dict):
            return {}

        compacted: Dict[str, Any] = {}
        for key in [
            "file_extension",
            "file_id",
            "conversation_id",
            "retrieval_context",
            "parsed_text",
        ]:
            value = context.get(key)
            if not value:
                continue
            if isinstance(value, str) and len(value) > 250:
                compacted[key] = value[:250] + "..."
            else:
                compacted[key] = value

        stm = context.get("stm_messages") or []
        ltm = context.get("ltm_memories") or []
        compacted["stm_count"] = len(stm) if isinstance(stm, list) else 0
        compacted["ltm_count"] = len(ltm) if isinstance(ltm, list) else 0
        return compacted
