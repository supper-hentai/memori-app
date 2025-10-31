from pydantic import BaseModel
from datetime import datetime
from typing import Optional

# 创建笔记时使用的模式
class NoteCreate(BaseModel):
    title: str
    content: str
    tags: Optional[str] = None

# 更新笔记时使用的模式  
class NoteUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    tags: Optional[str] = None

# 响应时返回的模式
class NoteResponse(BaseModel):
    id: int
    title: str
    content: str
    tags: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True  # 替换原来的 orm_mode