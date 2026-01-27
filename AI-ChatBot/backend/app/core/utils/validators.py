from jose import JWTError
from fastapi import UploadFile
from typing import List

from backend.app.core.security.jwt_manager import JWTManager
from backend.app.core.exceptions import AppException
from backend.app.core.config import settings
from backend.app.dependencies.file_dependencies import get_file_extension

# Function to validate token
def validate_token(token: str) -> bool:
    """
    This is the function for validating the JWT Token.

    Args:
        token (str): The JWT token to validate.

    Returns:
        bool: True if the token is valid, False otherwise.
    """
    if not token:
        return False
    if token.lower().startswith("Bearer "):
        token = token.split(" ",1)[1].strip()
    try:
        payload = JWTManager.verify_jwt_token(token)
        return payload is not None
    except JWTError:
        return False

# Function to Validate file extension.
def validate_file_extension(filename: str):
    """This is the function used to validate the extracted file extentions.

    Args:
        filename (str): File Name

    """
    ext = get_file_extension(filename)
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise AppException(
            status_code=400,
            message=f"File type .{ext} is not supported"
        )

# Funtion to Validate File Size < 7 MB
def validate_file_size(file: UploadFile):
    """This is the function used to validate and accept the file size less than 7 MB else reject.

    Args:
        file (UploadFile): File Details
    """
    file.file.seek(0, 2)
    size = file.file.tell()
    file.file.seek(0)

    size_mb = size / (1024 * 1024)

    if size_mb > settings.MAX_FILE_SIZE_MB:
        raise AppException(
            status_code=400,
            message=f"File {file.filename} exceeds {settings.MAX_FILE_SIZE_MB}MB limit"
        )

    return size

# Funtion to Validate File Counts
def validate_file_count(files: List[UploadFile]):
    """This is the function used to validate that not more tham 10 files can be uploaded at a time.

    Args:
        files (List[UploadFile]): List of Uploaded Files
    """
    if len(files) > settings.MAX_FILES_PER_REQUEST:
        raise AppException(
            status_code=400,
            message=f"Maximum {settings.MAX_FILES_PER_REQUEST} files allowed per request"
        )
