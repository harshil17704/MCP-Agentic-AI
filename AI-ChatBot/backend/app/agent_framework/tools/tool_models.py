from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Literal, Optional


ExecutionType = Literal["sequential", "parallel"]
SelectionSource = Literal["rule", "llm", "none"]
TransportType = Literal["internal", "http"]


@dataclass
class ToolDefinition:
    """Static tool metadata used for discovery and validation."""

    name: str
    description: str
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]
    supported_agents: List[str]
    tags: List[str] = field(default_factory=list)
    transport: TransportType = "internal"
    endpoint: Optional[str] = None
    method: str = "POST"
    timeout_seconds: float = 12.0
    retries: int = 1
    parallel_safe: bool = True


@dataclass
class ToolSelectionPlan:
    """Structured plan produced by the tool selection engine."""

    tools: List[str] = field(default_factory=list)
    execution_type: ExecutionType = "sequential"
    source: SelectionSource = "none"
    reasoning: str = ""


@dataclass
class ToolInvocationResult:
    """Normalized result for a single tool call."""

    tool: str
    success: bool
    output: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    duration_ms: float = 0.0
    status_code: Optional[int] = None


@dataclass
class ToolExecutionResult:
    """Normalized result for a full tool execution run."""

    plan: ToolSelectionPlan
    results: List[ToolInvocationResult] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    partial_failure: bool = False
    halted_reason: Optional[str] = None


@dataclass
class ProcessedToolResult:
    """Processed and merged tool output for downstream prompt/response use."""

    merged_text: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    had_success: bool = False
    had_failure: bool = False
