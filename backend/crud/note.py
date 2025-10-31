from sqlalchemy.orm import Session
from backend.models.note import Note
from backend.schemas.note import NoteCreate, NoteUpdate
from backend.utils.encoding_fix import *  # 导入编码修复
from backend.services.simple_ai_service import simple_ai_service  # 使用简单的AI服务
from datetime import datetime

def get_note(db: Session, note_id: int):
    return db.query(Note).filter(Note.id == note_id).first()

def get_notes(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Note).offset(skip).limit(limit).all()

def create_note(db: Session, note: NoteCreate):
    db_note = Note(
        title=note.title,
        content=note.content,
        tags=note.tags
    )
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    
    # 将新笔记添加到AI服务的内存存储
    simple_ai_service.add_note_to_store(
        note_id=db_note.id,
        title=db_note.title,
        content=db_note.content,
        tags=db_note.tags or ""
    )
    
    return db_note

def update_note(db: Session, note_id: int, note: NoteUpdate):
    db_note = db.query(Note).filter(Note.id == note_id).first()
    if db_note:
        update_data = note.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_note, field, value)
        db_note.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_note)
        
        # 更新内存存储中的笔记（简化处理：删除后重新添加）
        # 在实际应用中应该更新现有记录
        simple_ai_service.add_note_to_store(
            note_id=db_note.id,
            title=db_note.title,
            content=db_note.content,
            tags=db_note.tags or ""
        )
    return db_note

def delete_note(db: Session, note_id: int):
    db_note = db.query(Note).filter(Note.id == note_id).first()
    if db_note:
        db.delete(db_note)
        db.commit()
        return True
    return False

def search_notes(db: Session, query: str):
    return db.query(Note).filter(
        (Note.title.contains(query)) | 
        (Note.content.contains(query)) |
        (Note.tags.contains(query))
    ).all()