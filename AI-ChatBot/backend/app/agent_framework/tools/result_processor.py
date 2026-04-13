from __future__ import annotations

from typing import Any, Dict, List

from backend.app.agent_framework.tools.tool_models import ProcessedToolResult, ToolExecutionResult


class ToolResultProcessor:
    """Normalizes and merges tool outputs for agents."""

    def process(self, execution_result: ToolExecutionResult) -> ProcessedToolResult:
        """Process execution outputs into prompt-ready text and metadata."""
        success_items: List[str] = []
        failed_items: List[Dict[str, Any]] = []

        for item in execution_result.results:
            if item.success:
                summary = self._summarize_output(item.output)
                success_items.append(f"[{item.tool}] {summary}")
            else:
                failed_items.append(
                    {
                        "tool": item.tool,
                        "error": item.error,
                        "duration_ms": item.duration_ms,
                    }
                )

        merged_parts: List[str] = []
        if success_items:
            merged_parts.append("TOOL RESULTS:\n" + "\n".join(f"- {line}" for line in success_items))
        if failed_items:
            merged_parts.append(
                "TOOL FAILURES:\n"
                + "\n".join(
                    f"- {entry['tool']}: {entry.get('error', 'unknown_error')}" for entry in failed_items
                )
            )

        merged_text = "\n\n".join(merged_parts).strip()

        metadata = {
            "execution_type": execution_result.plan.execution_type,
            "selection_source": execution_result.plan.source,
            "selected_tools": execution_result.plan.tools,
            "successful_tools": [item.tool for item in execution_result.results if item.success],
            "failed_tools": [item.tool for item in execution_result.results if not item.success],
            "partial_failure": execution_result.partial_failure,
            "halted_reason": execution_result.halted_reason,
            "tool_results": [
                {
                    "tool": item.tool,
                    "success": item.success,
                    "duration_ms": item.duration_ms,
                    "error": item.error,
                    "output": self._sanitize_output(item.output),
                }
                for item in execution_result.results
            ],
        }

        return ProcessedToolResult(
            merged_text=merged_text,
            metadata=metadata,
            had_success=bool(success_items),
            had_failure=bool(failed_items),
        )

    def _summarize_output(self, output: Dict[str, Any]) -> str:
        if not output:
            return "No output"

        for key in ["summary", "answer", "result", "text", "caption", "query_result", "raw_text"]:
            value = output.get(key)
            if isinstance(value, str) and value.strip():
                return self._trim(value)

        if isinstance(output.get("items"), list):
            return f"{len(output['items'])} items returned"

        return self._trim(str(output))

    def _sanitize_output(self, output: Dict[str, Any]) -> Dict[str, Any]:
        sanitized: Dict[str, Any] = {}
        for key, value in (output or {}).items():
            if isinstance(value, str):
                sanitized[key] = self._trim(value)
            elif isinstance(value, list):
                sanitized[key] = value[:5]
            else:
                sanitized[key] = value
        return sanitized

    def _trim(self, value: str, max_len: int = 500) -> str:
        text = (value or "").strip()
        if len(text) <= max_len:
            return text
        return text[:max_len] + "..."
