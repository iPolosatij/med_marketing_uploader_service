from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os

from app.database import get_db
from app.models import User, UserFile
from app.auth import get_current_user
from app.utils import save_upload_file
from app.schemas import FileCreate, File as FileSchema

router = APIRouter()

@router.post("/upload/pdf")
async def upload_pdf(
    key_word: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        # Сохраняем файл
        filename = save_upload_file(file, "pdf", current_user.id)
        
        # Удаляем старый PDF файл пользователя, если есть
        old_file = db.query(UserFile).filter(
            UserFile.user_id == current_user.id,
            UserFile.file_type == "pdf"
        ).first()
        
        if old_file:
            # Удаляем физический файл
            old_file_path = f"uploads/pdf/{old_file.filename}"
            if os.path.exists(old_file_path):
                os.remove(old_file_path)
            # Удаляем запись из БД
            db.delete(old_file)
        
        # Создаем новую запись
        user_file = UserFile(
            user_id=current_user.id,
            file_type="pdf",
            filename=filename,
            key_word=key_word
        )
        
        db.add(user_file)
        db.commit()
        db.refresh(user_file)
        
        return {"message": "PDF uploaded successfully", "filename": filename}
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="File upload failed")

@router.post("/upload/image")
async def upload_image(
    key_word: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        # Сохраняем файл
        filename = save_upload_file(file, "image", current_user.id)
        
        # Удаляем старый image файл пользователя, если есть
        old_file = db.query(UserFile).filter(
            UserFile.user_id == current_user.id,
            UserFile.file_type == "image"
        ).first()
        
        if old_file:
            # Удаляем физический файл
            old_file_path = f"uploads/images/{old_file.filename}"
            if os.path.exists(old_file_path):
                os.remove(old_file_path)
            # Удаляем запись из БД
            db.delete(old_file)
        
        # Создаем новую запись
        user_file = UserFile(
            user_id=current_user.id,
            file_type="image",
            filename=filename,
            key_word=key_word
        )
        
        db.add(user_file)
        db.commit()
        db.refresh(user_file)
        
        return {"message": "Image uploaded successfully", "filename": filename}
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="File upload failed")

@router.get("/pdf/{key_word}")
async def get_pdf_by_keyword(key_word: str, db: Session = Depends(get_db)):
    file_record = db.query(UserFile).filter(
        UserFile.file_type == "pdf",
        UserFile.key_word == key_word
    ).first()
    
    if not file_record:
        raise HTTPException(status_code=404, detail="PDF not found")
    
    file_path = f"uploads/pdf/{file_record.filename}"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found on server")
    
    return FileResponse(
        path=file_path,
        media_type="application/pdf",
        filename=f"document_{key_word}.pdf"
    )

@router.get("/image/{key_word}")
async def get_image_by_keyword(key_word: str, db: Session = Depends(get_db)):
    file_record = db.query(UserFile).filter(
        UserFile.file_type == "image",
        UserFile.key_word == key_word
    ).first()
    
    if not file_record:
        raise HTTPException(status_code=404, detail="Image not found")
    
    file_path = f"uploads/images/{file_record.filename}"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found on server")
    
    # Определяем MIME тип по расширению
    ext = os.path.splitext(file_record.filename)[1].lower()
    media_types = {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.gif': 'image/gif',
        '.bmp': 'image/bmp',
        '.webp': 'image/webp'
    }
    
    media_type = media_types.get(ext, 'image/jpeg')
    
    return FileResponse(
        path=file_path,
        media_type=media_type,
        filename=f"image_{key_word}{ext}"
    )

@router.get("/my-files", response_model=list[FileSchema])
async def get_my_files(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    files = db.query(UserFile).filter(UserFile.user_id == current_user.id).all()
    return files