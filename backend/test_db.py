from utils.database import create_tables, SessionLocal
from models.note import Note

def test_database():
    try:
        # 创建表
        create_tables()
        print("✅ 数据库表创建成功")
        
        # 测试插入数据
        db = SessionLocal()
        test_note = Note(
            title="测试笔记",
            content="这是一个测试笔记的内容",
            tags="测试,示例"
        )
        db.add(test_note)
        db.commit()
        db.refresh(test_note)
        print(f"✅ 测试数据插入成功，ID: {test_note.id}")
        
        # 测试查询数据
        notes = db.query(Note).all()
        print(f"✅ 查询到 {len(notes)} 条笔记")
        
        db.close()
        
    except Exception as e:
        print(f"❌ 数据库测试失败: {e}")

if __name__ == "__main__":
    test_database()