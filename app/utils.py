import os
import secrets
from fastapi import UploadFile

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}
ALLOWED_PDF_EXTENSIONS = {".pdf"}

def save_upload_file(file: UploadFile, file_type: str, user_id: int):
    # Генерируем уникальное имя файла
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    if file_type == "pdf" and file_extension not in ALLOWED_PDF_EXTENSIONS:
        raise ValueError("Invalid PDF file")
    elif file_type == "image" and file_extension not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError("Invalid image file")
    
    # Создаем уникальное имя файла
    random_hex = secrets.token_hex(8)
    filename = f"{user_id}_{random_hex}{file_extension}"
    
    # Определяем путь для сохранения
    if file_type == "pdf":
        save_path = f"uploads/pdf/{filename}"
    else:
        save_path = f"uploads/images/{filename}"
    
    # Сохраняем файл
    with open(save_path, "wb") as buffer:
        content = file.file.read()
        buffer.write(content)
    
    return filename