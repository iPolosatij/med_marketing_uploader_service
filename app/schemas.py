from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_admin: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class FileBase(BaseModel):
    key_word: str

class FileCreate(FileBase):
    pass

class File(FileBase):
    id: int
    user_id: int
    file_type: str
    filename: str
    uploaded_at: datetime
    
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None