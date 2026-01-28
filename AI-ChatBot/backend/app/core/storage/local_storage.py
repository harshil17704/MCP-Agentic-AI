import os
from uuid import UUID
from fastapi import UploadFile
from backend.app.core.config import settings

class LocalStorage:
    """
    Local Storage class handling all local file storage operations.
    """

    base_dir = settings.BASE_FILE_PATH

    @classmethod
    def get_user_path(cls, user_id: UUID) -> str:
        """This is the function used get user path(i.e. User ID).

        Args:
            user_id (UUID): User ID

        Returns:
            str: File Path including User ID
        """
        return os.path.join(cls.base_dir, str(user_id))

    @classmethod
    def get_conversation_path(cls, user_id: UUID, conversation_id: UUID) -> str:
        """This is the function used to get conversation path(i.e. Conversation ID)

        Args:
            user_id (UUID): User ID
            conversation_id (UUID): Conversation

        Returns:
            str: File Path including Conversation ID
        """
        return os.path.join(cls.base_dir, str(user_id), str(conversation_id))

    @classmethod
    def ensure_directory(cls, path: str):
        os.makedirs(path, exist_ok=True)

    @classmethod
    async def save_file(
        cls,
        user_id: UUID,
        conversation_id: UUID,
        file: UploadFile,
        stored_name: str
    ) -> str:
        """
        This is the function used to save a file to:
            uploads/{user_id}/{conversation_id}/{stored_name}

        Args:
            user_id (UUID): User ID
            conversation_id (UUID): Conversation
            file (UploadFile): Uploaded File
            stored_name (str): File Name that a file is stored with.

        Returns:
            str: File Path
        """

        folder_path = cls.get_conversation_path(user_id, conversation_id)
        cls.ensure_directory(folder_path)

        full_path = os.path.join(folder_path, stored_name)

        await file.seek(0)
        content = await file.read()

        with open(full_path, "wb") as f:
            f.write(content)

        await file.seek(0)

        return full_path

    @classmethod
    def file_exists(cls, path: str) -> bool:
        return os.path.exists(path)

    @classmethod
    def delete_file(cls, path: str):
        if cls.file_exists(path):
            os.remove(path)

    @classmethod
    def delete_conversation_folder(cls, user_id: UUID, conversation_id: UUID):
        """
        Optional Operation: delete all files of a conversation
        """
        folder_path = cls.get_conversation_path(user_id, conversation_id)
        if os.path.exists(folder_path):
            for file in os.listdir(folder_path):
                os.remove(os.path.join(folder_path, file))
            os.rmdir(folder_path)
