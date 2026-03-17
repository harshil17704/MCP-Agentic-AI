from backend.app.repository.base_query import BaseQuery
from backend.app.models.files import Files, FileStatusEnum
from sqlmodel import select
from uuid import UUID
from datetime import datetime


class FilesQuery(BaseQuery):
    """
    Query class for handing uploading files and storing file details.

    Args:
        BaseQuery : Base Query class for common database operations.
    """

    def __init__(self, session):
        super().__init__(session)

    def create_file(self, data, user_id : UUID, conversation_id : UUID):
        """This is the function used for adding details of uploaded files to database.

        Args:
            data (dict): File Details Payload
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID

        Returns:
            File: File Object
        """
        new_file = Files(**data.dict(), user_id = user_id, conversation_id = conversation_id)
        return self.save(new_file)

    def get_file_by_id(self, id : UUID, user_id : UUID, conversation_id : UUID):
        """This is the function used for fetching file details using its ID.

        Args:
            id (UUID): File ID
            user_id (UUID): User ID
            converation_id (UUID): Conversation ID

        Returns:
            File : File Object
        """

        file = select(Files).where(Files.id == id, Files.user_id == user_id, Files.conversation_id == conversation_id)
        return self.session.exec(file).first()

    def get_file_by_checksum(self, checksum : str, user_id : UUID, conversation_id : UUID):
        """This is the function used for fetching file using its checksum.

        Args:
            checksum (str): File Checksum
            user_id (UUID): User ID
            conversation (UUID): Conversation ID

        Returns:
            File : File Object
        """
        file = select(Files).where(Files.checksum == checksum, Files.user_id == user_id, Files.conversation_id == conversation_id)
        return self.session.exec(file).first()

    def get_list_of_files(self, user_id : UUID, conversation_id : UUID):
        """This is the function used to fetch the list of files uploaded by user in a particular conversation.

        Args:
            user_id (UUID): User ID
            conversaion_id (UUID): Conversation ID

        Returns:
            List[File] : List of Files Uploaded
        """
        files = select(Files).where(Files.user_id == user_id, Files.conversation_id == conversation_id)
        return self.session.exec(files).all()

    def update_file_status(self, status : FileStatusEnum, id : UUID, user_id : UUID, conversation_id : UUID):
        """This is the function used to update the status of the file.

        Status:
            uploaded = "uploaded"
            processing = "processing"
            ready = "ready"

        Args:
            status (FileStatusEnum): File Status
            id (UUID): File ID
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
        """
        file = self.get_file_by_id(id, user_id, conversation_id)
        return self.update(file, {"status": status})

    def update_number_of_chunks(self, num_chunks : int, id : UUID, user_id : UUID, conversation_id : UUID):
        """This is the fuunction used to update the number of chunks field for the specified file.

        Args:
            num_chunks (int): Number of Chunks that file is divided into.
            id (UUID): File ID
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
        """
        file = self.get_file_by_id(id, user_id, conversation_id)
        return self.update(file, {"num_chunks": num_chunks})

    def update_processed_at(self, processed_at : datetime, id : UUID, user_id : UUID, conversation_id : UUID):
        """This is the fuunction used to update the file processed time.

        Args:
            processed_at (datetime): Time when File is Processed.
            id (UUID): File ID
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
        """
        file = self.get_file_by_id(id, user_id, conversation_id)
        return self.update(file, {"processed_at": processed_at})

    def update_parent_message_id(self, parent_message_id : UUID, id : UUID, user_id : UUID, conversation_id : UUID):
        """This is the fuunction used to update the parent_message_id field.

        Args:
            parent_message_id (UUID): Parent Message ID.
            id (UUID): File ID
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
        """
        file = self.get_file_by_id(id, user_id, conversation_id)
        return self.update(file, {"parent_message_id": parent_message_id})

    def delete_file(self, id : UUID, user_id : UUID, conversation_id : UUID):
        """This is the fuunction used to delete the specified file.

        Args:
            id (UUID): File ID
            user_id (UUID): User ID
            conversation_id (UUID): Conversation ID
        """
        file = self.get_file_by_id(id, user_id, conversation_id)
        return self.delete(file)
