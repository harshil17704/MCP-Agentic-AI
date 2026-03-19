import json
import hashlib
from pathlib import Path
from uuid import UUID
from typing import Dict, Any
from datetime import datetime
import re
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


from backend.app.services.base_services import BaseService
from backend.app.services.conversation_services import ConversationServices
from backend.app.services.messages_services import MessageServices
from backend.app.repository.file_query import FilesQuery
from backend.app.schemas.files import FileCreate
from backend.app.models.files import FileStatusEnum
from backend.app.file_generation.context_builder import ContextBuilder
from backend.app.file_generation.format_resolver import FormatResolver
from backend.app.file_generation.validators import OutputValidator
from backend.app.file_generation.mime_type import MIME_TYPES
from backend.app.core.llm.gemini_client import GeminiClient
from backend.app.core.config import settings
from backend.app.models.messages import MessageRole
from backend.app.schemas.messages import MessageCreate
from backend.app.core.tokenizer.token_counter import TokenCounter
from backend.app.repository.messages_query import MessageQuery

class FileGenerationServices(BaseService):
    """
    Service Class used for context-aware file generation related operations.

    Args:
        BaseService: Base service class for common functionality.
    """

    def __init__(self, session, llm_client: GeminiClient):
        self.session = session

        self.conversation_services = ConversationServices(session)
        self.message_services = MessageServices(session)
        self.message_queries = MessageQuery(session)
        self.file_queries = FilesQuery(session)
        self.gemini_client = llm_client
        self.format_resolver = FormatResolver()
        self.context_builder = ContextBuilder(session)
        self.token_counter = TokenCounter()
        self.output_dir = Path(settings.GENERATED_FILE_PATH)
        self.output_dir.mkdir(exist_ok=True)


    async def generate_file(self, *, conversation_id : UUID, user_id : UUID, user_prompt : str, parent_message_id : UUID) -> Dict[str, Any]:
        """This is the service function used to generate file contents.

        Args:
            conversation_id (UUID): Conversation ID
            user_id (UUID): User ID
            user_prompt (str): User Prompt
        """
        conversation_response = await self.conversation_services.get_conversation_by_id(conversation_id, user_id)
        conversation = conversation_response["data"]

        output_format = self.format_resolver.resolve(user_message = user_prompt, conversation_summary = conversation.summary)

        context = await self.context_builder.build(conversation_id = conversation_id, user_id = user_id, output_format = output_format)


        template = self._load_template(output_format)

        final_prompt = self._build_prompt(template = template, context = context, user_prompt = user_prompt)

        llm_output = await self._get_llm_output(final_prompt)

        is_valid, error = OutputValidator.validate(output_format, llm_output)
        if not is_valid:
            return self.unprocessable(message=f"File validation failed: {error}")

        file_path, file_name = self._save_file(content = llm_output, topic = conversation.title, output_format = output_format)

        extension = output_format
        mime_type = MIME_TYPES[output_format]
        size = len(llm_output.encode("utf-8"))
        checksum = hashlib.sha256(
            llm_output.encode("utf-8")
        ).hexdigest()

        data = FileCreate(
            filename = file_name,
            stored_filename = file_name,
            extension = extension,
            mime_type = mime_type,
            size = size,
            storage_path = str(file_path),
            checksum = checksum,
            status=FileStatusEnum.generated,
            num_chunks=0,
            processed_at=None,
            parent_message_id=parent_message_id
        )
        created_file = self.file_queries.create_file(data = data, user_id = user_id, conversation_id = conversation_id)

        ai_resp_content="Your file has been generated. You can preview or download it below."
        assistant_message = MessageCreate(
            role=MessageRole.ASSISTANT,
            content=ai_resp_content,
            token_count=self.token_counter.count_tokens(ai_resp_content),
            parent_message_id=parent_message_id
        )

        ai_message = self.message_queries.create_message(assistant_message, conversation_id, user_id)

        updated_file = self.file_queries.update_parent_message_id(ai_message.id, created_file.id, user_id, conversation_id)

        return {
            "file_id": updated_file.id,
            "filename": updated_file.filename,
            "format": output_format,
            "mime_type": mime_type,
            "size": size,
            "parent_message_id": updated_file.parent_message_id,
            "preview": llm_output[:500],
        }

    # Helper Functions
    def _load_template(self, output_format: str) -> str:
        """This is the function to load prompt template based on output format.

        Args:
            output_format (str): Output File Extention
        """

        base_path = Path(
            "backend/app/file_generation/templates"
        )

        if output_format == "md":
            template_file = base_path / "md" / "base.md"
        else:
            template_file = base_path / output_format / "base.txt"

        if not template_file.exists():
            return self.not_found(message=f"Template not found for format: {output_format}")

        return template_file.read_text(encoding="utf-8")

    def _build_prompt(self, template: str, context: dict, user_prompt: str) -> str:
        """This is the function used to inject context and user prompt into template.

        Args:
            template (str): Template Type
            context (dict): Context
            user_prompt (str): User Message
        """

        try:
            context_str = json.dumps(context, indent=2, ensure_ascii=False)
        except Exception as e:
            return self.unprocessable(message="Failed to serialize the prompt")

        return (
            template
            .replace("{{context}}", context_str)
            .replace("{{user_prompt}}", user_prompt)
        )

    def _save_file(self, *, content: str, topic: str, output_format: str):
        """This is the function used to generate file_name and save the generated content into that file.

        Args:
            content (str): Generated Content
            topic (str): Conversation Title
            output_format (str): Output File Format
        """
        safe_topic = topic.lower().strip() if topic else "generated_file"
        safe_topic = safe_topic.replace(" ", "_")
        safe_topic = re.sub(r"[^a-z0-9_-]", "", safe_topic)
        safe_topic = safe_topic[:50]

        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        file_name = f"{safe_topic}_{output_format}_{timestamp}.{output_format}"
        file_path = self.output_dir / file_name

        if output_format == "pdf":
            self._save_pdf(file_path, content)
        else:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)

        return file_path, file_name


    def _build_preview(self, output_format: str, content: str):
        """This is the function used to preview the output file.

        Args:
            output_format (str): File Format
            content (str): File Content
        """
        if output_format == "csv":
            return "\n".join(content.splitlines()[:5])

        if output_format == "json":
            try:
                parsed = json.loads(content)
                return json.dumps(parsed, indent=2)[:1000]
            except Exception:
                return content[:500]

        return content[:500]

    async def _get_llm_output(self, prompt: str) -> str:
        """This is the function used to collect streaming LLM output into a single string for file generation.

        Args:
            prompt (str): Prompt
        """
        full_response = ""

        async for chunk in self.gemini_client.stream_response(prompt):
            full_response += chunk

        return full_response

    def _save_pdf(self, file_path, content: str):
        """This is the function used to generate a valid, standards-compliant PDF

        Args:
            file_path (_type_): File Path
            content (str): Content
        """
        c = canvas.Canvas(str(file_path), pagesize=A4)
        width, height = A4

        x_margin = 40
        y_margin = 800
        line_height = 14

        y = y_margin

        for line in content.split("\n"):
            if y < 40:
                c.showPage()
                y = y_margin

            c.drawString(x_margin, y, line)
            y -= line_height

        c.save()
