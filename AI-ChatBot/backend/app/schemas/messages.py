from sqlmodel import SQLModel, Field
from backend.app.models.messages import MessageRole

class UserMessageCreate(SQLModel):
    role: MessageRole = Field(default=MessageRole.USER)
    content: str

class AssistantMessageCreate(SQLModel):
    role: MessageRole = Field(default=MessageRole.ASSISTANT)
    content: str

class UserMessageUpdate(SQLModel):
    role: MessageRole = Field(default=MessageRole.USER)
    content: str
0
class AssistantMessageUpdate(SQLModel):
    role: MessageRole = Field(default=MessageRole.ASSISTANT)
    content: str
    token_count: int
    parent_message_id: Optional[UUID] = None

class UserMessageCreate(SQLModel):
    content: str
