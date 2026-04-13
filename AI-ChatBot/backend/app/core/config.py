from dotenv import load_dotenv
import os
from pathlib import Path
from typing import List

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_RUNTIME_ROOT = Path(
    os.getenv("APP_RUNTIME_ROOT", str(Path.home() / ".chatmind_runtime"))
).resolve()

class Settings:
    """
    Application configuration settings.

    This class defines all core configuration values used throughout the
    application, including database configuration, JWT settings, and
    public (unauthenticated) route prefixes.

    Attributes:
    """

    APP_NAME : str = os.getenv("APP_NAME")
    DEBUG : bool = os.getenv("DEBUG") == "True"

    # Databse Configuration

    DB_TYPE : str = os.getenv("DB_TYPE")
    DATABASE_URL : str = os.getenv("DATABASE_URL")

    # JWT Configuration

    JWT_SECRET_KEY : str = os.getenv("SECRET_KEY")
    JWT_ALGORITHM : str = os.getenv("ALGORITHM")
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES : int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

    # Public Paths - Paths that don't require JWT Authentication

    PUBLIC_PATH: List[str] = ["/login", "/register", "/auth/login", "/auth/register", "/docs", "/stream", "/openapi.json", "/conversation/import"]

    # ChromaDB Configurations
    CHROMA_COLLECTION_NAME = "uploaded_documents"
    CHROMA_PERSIST_DIR = str(
        Path(
            os.getenv(
                "CHROMA_PERSIST_DIR",
                str(DEFAULT_RUNTIME_ROOT / "chroma_data"),
            )
        ).resolve()
    )

    # File Validations
    MAX_FILE_SIZE_MB = 7
    MAX_FILES_PER_REQUEST = 10

    ALLOWED_EXTENSIONS = {
        # Documents
        "pdf", "docx", "txt", "md",
        # Images
        "jpg", "jpeg", "png",
        # Code
        "js", "py", "json", "html", "css",
        # Data
        "csv", "xlsx"
    }

    # Local Storage of Uploaded Files
    BASE_FILE_PATH = str(
        Path(
            os.getenv(
                "BASE_FILE_PATH",
                str(DEFAULT_RUNTIME_ROOT / "uploads"),
            )
        ).resolve()
    )
    GENERATED_FILE_PATH = str(
        Path(
            os.getenv(
                "GENERATED_FILE_PATH",
                str(DEFAULT_RUNTIME_ROOT / "generated_files"),
            )
        ).resolve()
    )

    # Embeddings Provider
    PROVIDER = os.getenv("EMBEDDING_PROVIDER", "fastembed")
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

    # Gemini API Key
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
    TAVILY_SEARCH_DEPTH = os.getenv("TAVILY_SEARCH_DEPTH", "basic")
    MCP_TOOL_REGISTRY_CONFIG_PATH = os.getenv("MCP_TOOL_REGISTRY_CONFIG_PATH")
    MCP_TOOL_TIMEOUT_SECONDS = float(os.getenv("MCP_TOOL_TIMEOUT_SECONDS", "12"))
    MCP_TOOL_MAX_RETRIES = int(os.getenv("MCP_TOOL_MAX_RETRIES", "2"))
    MCP_MAX_TOOL_CALLS = int(os.getenv("MCP_MAX_TOOL_CALLS", "6"))
    MCP_MAX_CHAIN_DEPTH = int(os.getenv("MCP_MAX_CHAIN_DEPTH", "6"))
    MCP_MAX_TOOL_PAYLOAD_CHARS = int(os.getenv("MCP_MAX_TOOL_PAYLOAD_CHARS", "12000"))

    # Ollama
    # OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")

    # HuggingFace Summarizer
    SUMMERIZER_MODEL_NAME = os.getenv("SUMMERIZER_MODEL_NAME")

    # STM
    STM_MESSAGE_LIMIT = 15

    # Token Management
    MAX_CONTEXT_TOKENS = 3000

    # LTM
    LTM_TOP_K = 5

    # Summarization
    SUMMARY_TRIGGER_RATIO = 0.7

    # File Generation - File Format
    EXPLICIT_KEYWORDS = {
        "txt": ["txt", "text file", "plain text"],
        "md": ["md", "markdown"],
        "json": ["json", "JSON"],
        "csv": ["csv", "spreadsheet", "table"],
        "pdf": ["pdf", "report", "document"]
    }

    INTENT_KEYWORDS = {
        "report": "pdf",
        "summary": "md",
        "documentation": "md",
        "table": "csv",
        "dataset": "csv",
        "data": "json",
        "config": "json",
        "logs": "txt",
        "notes": "txt"
    }

    DEFAULT_FORMAT = "txt"


settings = Settings()
