from sqlmodel import SQLModel

class MessageCreate(SQLModel):
    content: str

class MessageUpdate(SQLModel):
    content: str

class WebSocketMessage(SQLModel):
    type: str
    content: str
