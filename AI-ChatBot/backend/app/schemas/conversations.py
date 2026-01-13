from sqlmodel import SQLModel

class ConversationCreate(SQLModel):
    title: str

class ConversationUpdate(SQLModel):
    title: str

    
