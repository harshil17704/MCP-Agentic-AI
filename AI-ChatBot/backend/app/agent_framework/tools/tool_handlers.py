from __future__ import annotations

import asyncio
import ast
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

import httpx
import pandas as pd
import pytesseract
from lxml import html as lxml_html
from PIL import Image

from backend.app.core.config import settings
from backend.app.core.llm.gemini_client import GeminiClient
from backend.app.parser.pdf_parser import PDFParser


class ToolHandlers:
    """Production-ready implementations for MCP internal tools."""

    def __init__(self, llm_client: GeminiClient | None = None) -> None:
        self.llm_client = llm_client
        self.pdf_file_parser = PDFParser()

    async def web_search(self, payload: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        query = (
            payload.get("search_query")
            or payload.get("query")
            or context.get("query_without_mentions")
            or ""
        ).strip()
        max_results = int(payload.get("max_results", 5))

        if not query:
            return {"results": [], "count": 0, "error": "missing_query"}
        if not settings.TAVILY_API_KEY:
            return {"results": [], "count": 0, "error": "missing_tavily_api_key"}

        body = {
            "api_key": settings.TAVILY_API_KEY,
            "query": query,
            "search_depth": settings.TAVILY_SEARCH_DEPTH,
            "max_results": max(1, min(max_results, 10)),
            "include_answer": False,
            "include_raw_content": False,
        }

        async with httpx.AsyncClient(timeout=14.0) as client:
            response = await client.post("https://api.tavily.com/search", json=body)
            response.raise_for_status()
            data = response.json()

        items = []
        for row in data.get("results", []):
            title = row.get("title", "")
            content = row.get("content", "")
            url = row.get("url", "")
            if title or content:
                items.append(
                    {
                        "title": title,
                        "snippet": self._trim(content, 1000),
                        "url": url,
                    }
                )

        return {
            "results": items,
            "count": len(items),
            "query": query,
        }

    async def scraper(self, payload: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        url = (
            payload.get("url")
            or self._extract_url(payload.get("query", ""))
            or self._extract_url_from_previous(payload.get("previous_output", {}))
        )

        if not url:
            return {"url": "", "title": "", "text": "", "error": "missing_url"}

        async with httpx.AsyncClient(timeout=14.0, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
            source = response.text

        document = lxml_html.fromstring(source)
        title = ""
        title_nodes = document.xpath("//title/text()")
        if title_nodes:
            title = str(title_nodes[0]).strip()

        text = re.sub(r"\s+", " ", document.text_content() or "").strip()

        return {
            "url": url,
            "title": title,
            "text": self._trim(text, 4500),
        }

    async def summarizer(self, payload: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        source_text = (
            payload.get("text")
            or payload.get("content")
            or self._extract_best_text(payload.get("previous_output", {}))
            or context.get("retrieval_context")
            or context.get("parsed_text")
            or ""
        )
        if not source_text:
            return {"summary": "", "error": "missing_text"}

        if not self.llm_client:
            return {"summary": self._trim(source_text, 1200)}

        prompt = (
            "Summarize the following content accurately and concisely. "
            "Keep factual details and avoid adding new claims.\n\n"
            f"{self._trim(source_text, 9000)}"
        )
        response = self.llm_client.client.models.generate_content(
            model=self.llm_client.model,
            contents=prompt,
        )
        summary = (getattr(response, "text", "") or "").strip()
        return {
            "summary": summary or self._trim(source_text, 1200),
        }

    async def code_executor(self, payload: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        language = str(payload.get("language", "python")).lower()
        if language not in {"python", "py"}:
            return {
                "return_code": 1,
                "stdout": "",
                "stderr": f"unsupported_language: {language}",
            }

        code = payload.get("code") or self._extract_code(payload.get("query", ""))
        if not code:
            return {
                "return_code": 1,
                "stdout": "",
                "stderr": "missing_code",
            }

        return await asyncio.to_thread(self._execute_python, code)

    async def linter(self, payload: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        del context
        code = payload.get("code") or self._extract_code(payload.get("query", ""))
        if not code:
            return {"is_clean": False, "issues": ["missing_code"]}

        issues: List[str] = []
        try:
            ast.parse(code)
        except SyntaxError as exc:
            issues.append(f"syntax_error: line={exc.lineno} msg={exc.msg}")

        issues.extend(await asyncio.to_thread(self._run_py_compile, code))

        return {
            "is_clean": len(issues) == 0,
            "issues": issues,
        }

    async def csv_parser(self, payload: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        df = await asyncio.to_thread(self._load_dataframe, payload, context)
        if df is None:
            return {"columns": [], "row_count": 0, "preview": [], "error": "missing_tabular_data"}

        preview = df.head(20).to_dict(orient="records")
        return {
            "columns": [str(col) for col in df.columns.tolist()],
            "row_count": int(len(df)),
            "preview": preview,
        }

    async def dataframe_query(self, payload: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        df = await asyncio.to_thread(self._load_dataframe, payload, context)
        if df is None:
            return {"query_result": [], "error": "missing_tabular_data"}

        query_expression = (
            payload.get("query_expression")
            or payload.get("expression")
            or payload.get("query")
            or ""
        ).strip()

        if not query_expression:
            return {
                "query_result": df.head(10).to_dict(orient="records"),
                "info": "query_expression_missing_returned_head",
            }

        lowered = query_expression.lower()
        if lowered.startswith("head"):
            number = self._extract_number(lowered, default=10)
            result_df = df.head(number)
        elif lowered.startswith("tail"):
            number = self._extract_number(lowered, default=10)
            result_df = df.tail(number)
        elif lowered.startswith("describe"):
            result_df = df.describe(include="all").fillna("")
        else:
            try:
                result_df = df.query(query_expression)
            except Exception:
                return {
                    "query_result": [],
                    "error": "invalid_query_expression",
                }

        return {
            "query_result": result_df.head(50).to_dict(orient="records"),
            "result_count": int(len(result_df)),
        }

    async def pdf_parser(self, payload: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        file_path = payload.get("file_path") or context.get("file_path")
        if not file_path:
            return {"text": "", "error": "missing_file_path"}

        path = Path(str(file_path))
        if not path.exists():
            return {"text": "", "error": "file_not_found"}

        text = await self.pdf_file_parser.parse(str(path))
        return {
            "text": self._trim(text, 10000),
            "char_count": len(text or ""),
        }

    async def semantic_search(self, payload: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        query = (payload.get("query") or "").lower().strip()
        chunks = payload.get("chunks") or context.get("retrieval_chunks") or []

        if not isinstance(chunks, list) or not chunks:
            retrieval_context = context.get("retrieval_context", "")
            if retrieval_context:
                return {
                    "matches": [
                        {
                            "score": 1,
                            "text": self._trim(retrieval_context, 2500),
                        }
                    ],
                    "count": 1,
                }
            return {"matches": [], "count": 0, "error": "missing_retrieval_context"}

        scored: List[Tuple[int, Dict[str, Any]]] = []
        query_tokens = {token for token in re.findall(r"\w+", query) if len(token) > 2}
        for chunk in chunks:
            text = str(chunk.get("text", ""))
            tokens = set(re.findall(r"\w+", text.lower()))
            score = len(query_tokens.intersection(tokens))
            scored.append((score, chunk))

        scored.sort(key=lambda item: item[0], reverse=True)
        top = [
            {
                "score": score,
                "text": self._trim(row.get("text", ""), 1500),
                "chunk_id": str(row.get("chunk_id", "")),
            }
            for score, row in scored[:5]
            if row.get("text")
        ]

        return {
            "matches": top,
            "count": len(top),
        }

    async def ocr(self, payload: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        file_path = payload.get("file_path") or context.get("file_path")
        if not file_path:
            return {"raw_text": "", "error": "missing_file_path"}

        path = Path(str(file_path))
        if not path.exists():
            return {"raw_text": "", "error": "file_not_found"}

        text = await asyncio.to_thread(self._run_ocr, path)
        return {
            "raw_text": self._trim(text, 8000),
            "char_count": len(text or ""),
        }

    async def caption_generator(self, payload: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        file_path = payload.get("file_path") or context.get("file_path")
        if not file_path:
            return {"caption": "", "error": "missing_file_path"}

        path = Path(str(file_path))
        if not path.exists():
            return {"caption": "", "error": "file_not_found"}

        try:
            from backend.app.parser.image_parser import ImageParser

            image_parser = ImageParser()
            caption = await image_parser.parse(str(path))
        except Exception as exc:
            return {"caption": "", "error": f"caption_generation_failed: {str(exc)}"}
        return {
            "caption": self._trim(caption, 4000),
        }

    async def memory_lookup(self, payload: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        query = (payload.get("query") or "").lower().strip()
        stm = context.get("stm_messages") or []
        ltm = context.get("ltm_memories") or []

        stm_items = []
        for item in stm:
            role = getattr(item, "role", None) or item.get("role", "")
            content = getattr(item, "content", None) or item.get("content", "")
            stm_items.append({"role": str(role), "content": str(content)})

        ltm_items = []
        for item in ltm:
            content = getattr(item, "content", None) or item.get("content", "")
            if content:
                ltm_items.append({"content": str(content)})

        combined = [
            {"source": "stm", "content": row.get("content", "")} for row in stm_items
        ] + [
            {"source": "ltm", "content": row.get("content", "")} for row in ltm_items
        ]

        if query:
            query_tokens = {token for token in re.findall(r"\w+", query) if len(token) > 2}
            ranked = []
            for row in combined:
                tokens = set(re.findall(r"\w+", row.get("content", "").lower()))
                score = len(query_tokens.intersection(tokens))
                if score:
                    ranked.append((score, row))
            ranked.sort(key=lambda item: item[0], reverse=True)
            selected = [row for _, row in ranked[:8]]
        else:
            selected = combined[-8:]

        return {
            "matches": selected,
            "count": len(selected),
        }

    def _extract_best_text(self, payload: Dict[str, Any]) -> str:
        for key in ["text", "summary", "caption", "raw_text", "result"]:
            value = payload.get(key)
            if isinstance(value, str) and value.strip():
                return value

        items = payload.get("results") or payload.get("items")
        if isinstance(items, list):
            chunks = []
            for row in items[:8]:
                if isinstance(row, dict):
                    title = row.get("title", "")
                    snippet = row.get("snippet", "")
                    chunks.append(f"{title}: {snippet}".strip())
                else:
                    chunks.append(str(row))
            return "\n".join(chunks)

        return ""

    def _extract_code(self, query: str) -> str:
        if not query:
            return ""

        fenced = re.findall(r"```(?:python|py)?\n([\s\S]*?)```", query)
        if fenced:
            return fenced[0].strip()

        return ""

    def _execute_python(self, code: str) -> Dict[str, Any]:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as tmp:
            tmp.write(code)
            tmp_path = Path(tmp.name)

        try:
            process = subprocess.run(
                [sys.executable, str(tmp_path)],
                capture_output=True,
                text=True,
                timeout=12,
                check=False,
            )
            return {
                "return_code": process.returncode,
                "stdout": self._trim(process.stdout, 6000),
                "stderr": self._trim(process.stderr, 6000),
            }
        finally:
            try:
                tmp_path.unlink(missing_ok=True)
            except Exception:
                pass

    def _run_py_compile(self, code: str) -> List[str]:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as tmp:
            tmp.write(code)
            tmp_path = Path(tmp.name)

        issues: List[str] = []
        try:
            process = subprocess.run(
                [sys.executable, "-m", "py_compile", str(tmp_path)],
                capture_output=True,
                text=True,
                timeout=8,
                check=False,
            )
            if process.returncode != 0:
                stderr = (process.stderr or process.stdout or "").strip()
                issues.append(self._trim(stderr, 600))
        finally:
            try:
                tmp_path.unlink(missing_ok=True)
            except Exception:
                pass

        return issues

    def _load_dataframe(self, payload: Dict[str, Any], context: Dict[str, Any]) -> pd.DataFrame | None:
        file_path = payload.get("file_path") or context.get("file_path")
        csv_text = payload.get("csv_text")

        if file_path:
            path = Path(str(file_path))
            if not path.exists():
                return None
            extension = str(path.suffix).lower().lstrip(".")
            if extension == "csv":
                return pd.read_csv(path)
            if extension in {"xlsx", "xls"}:
                return pd.read_excel(path)

        if isinstance(csv_text, str) and csv_text.strip():
            return pd.read_csv(io.StringIO(csv_text))

        parsed_preview = context.get("parsed_text")
        if isinstance(parsed_preview, str) and parsed_preview.strip():
            # Attempt lightweight CSV parse when parsed text is raw CSV-like content.
            if "," in parsed_preview and "\n" in parsed_preview:
                try:
                    return pd.read_csv(io.StringIO(parsed_preview))
                except Exception:
                    return None
        return None

    def _run_ocr(self, path: Path) -> str:
        image = Image.open(path)
        return pytesseract.image_to_string(image)

    def _extract_number(self, text: str, default: int) -> int:
        match = re.search(r"\((\d+)\)", text)
        if match:
            return max(1, min(int(match.group(1)), 200))
        return default

    def _extract_url(self, query: str) -> str:
        match = re.search(r"https?://[^\s]+", query or "")
        return match.group(0) if match else ""

    def _extract_url_from_previous(self, previous: Dict[str, Any]) -> str:
        if not isinstance(previous, dict):
            return ""
        results = previous.get("results")
        if isinstance(results, list):
            for row in results:
                if isinstance(row, dict) and row.get("url"):
                    return str(row.get("url"))
        return ""

    def _trim(self, value: str, max_len: int = 2000) -> str:
        text = (value or "").strip()
        if len(text) <= max_len:
            return text
        return text[:max_len] + "..."
