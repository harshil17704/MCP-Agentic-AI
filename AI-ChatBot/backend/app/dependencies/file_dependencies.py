import hashlib
from fastapi import UploadFile
from backend.app.models.files import Files
from uuid import UUID

def get_file_extension(filename: str) -> str:
    """This is the function used for extracting file extension.

    Args:
        filename (str): File Name

    Returns:
        str: Extension (like, .docx, .csv, .png, etc.)
    """
    return filename.split(".")[-1].lower()


async def generate_checksum(file: UploadFile) -> str:
    """
    This is the function used to generate SHA256 checksum of file contents.

    Args:
        file (UploadFile): Uploaded File

    Returns:
        str: Generated Checksum
    """
    hasher = hashlib.sha256()

    await file.seek(0)
    content = await file.read()
    hasher.update(content)
    await file.seek(0)

    return hasher.hexdigest()

def generate_safe_filename(filename : str) -> str:
    """This is the function used to generate a safe stored filename.

    Args:
        filename (str): Filename of the file that user has uploaded.

    Returns:
        str: Generated Safe filename.
    """
    extention = get_file_extension(filename )
    unique_part = hashlib.md5(filename .encode()).hexdigest()
    return f"{unique_part}.{extention}"
