import os
import uuid
from app.core.config import settings

def secure_filename(filename: str) -> str:
    name = str(uuid.uuid4()) + '_' + os.path.basename(filename)
    return name
