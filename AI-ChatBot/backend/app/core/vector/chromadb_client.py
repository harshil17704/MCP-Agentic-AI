import chromadb
from backend.app.core.config import settings
import os
import logging


logger = logging.getLogger(__name__)

class ChromaClient:
    """This is the class used for creating Chroma DB Client to store the vector embeddings of files and images uploaded by the user.
    """
    def __init__(self):
        self.client = chromadb.PersistentClient(path = settings.CHROMA_PERSIST_DIR)
        logger.info(
            "[Chroma] Persist dir: %s",
            os.path.abspath(settings.CHROMA_PERSIST_DIR),
        )

    def get_collection(self, name : str):
        """This is the function for fetching the data stored in the Chroma DB.

        Args:
            name : Collection Name. Defaults to settings.CHROMA_COLLECTION_NAME.
        """
        return self.client.get_or_create_collection(name = name)
