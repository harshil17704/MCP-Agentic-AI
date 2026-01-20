import chromadb
from chromadb.config import Settings
from backend.app.core.config import Settings as settings


class ChromaClient:
    """This is the class used for creating Chroma DB Client to store the vector embeddings of files and images uploaded by the user.
    """
    def __int__(self):
        self.client = chromadb.Client(Settings(
            persist_directory = settings.CHROMA_PERSIST_DIR,
            anonymized_telemetry = False
        ))

    def get_collection(self, name = settings.CHROMA_COLLECTION_NAME):
        """This is the function for fetching the data stored in the Chroma DB.

        Args:
            name : Collection Name. Defaults to settings.CHROMA_COLLECTION_NAME.
        """
        return self.client.get_or_create_collection(name = name)
