from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import os
import sys
from dotenv import load_dotenv
from PIL import Image
import pytesseract
import io
import re
import logging

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 设置 Tesseract 路径
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# 添加项目根目录到 Python 路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
sys.path.insert(0, project_root)

# 导入其他模块
try:
    from backend.crud import note as crud_note
    from backend.schemas import note as schemas_note
    from backend.utils.database import get_db, create_tables
    from backend.services.simple_ai_service import simple_ai_service
    print("✓ 所有模块导入成功")
except ImportError as e:
    print(f"✗ 模块导入失败: {e}")
    # 创建空的服务类避免后续错误
    class SimpleAIService:
        def generate_summary(self, text): return "摘要功能暂不可用"
        def ask_question(self, question): return "AI功能暂不可用"
        def search_similar_notes(self, query): return []
    simple_ai_service = SimpleAIService()

# 加载环境变量
load_dotenv()

# 创建FastAPI应用
app = FastAPI(
    title="Memori API",
    description="智能个人知识管理助手",
    version="0.1.0"
)

# 添加CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """启动时创建数据库表"""
    try:
        create_tables()
        print("✓ 数据库表创建成功")
    except Exception as e:
        print(f"✗ 数据库表创建失败: {e}")

@app.get("/")
async def root():
    return {"message": "欢迎使用 Memori API!", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# OCR状态检查
@app.get("/ocr/check")
async def check_ocr_status():
    """检查OCR功能状态"""
    try:
        version = pytesseract.get_tesseract_version()
        return {
            "status": "ready",
            "tesseract_version": str(version),
            "tesseract_path": pytesseract.pytesseract.tesseract_cmd
        }
    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "solution": "请确保已安装Tesseract OCR并配置正确路径"
        }

# 方法1：使用 UploadFile（推荐）
@app.post("/ocr/extract-text")
async def extract_text_from_image(file: UploadFile = File(...)):
    """从上传的图片中提取文字"""
    logger.info("=== OCR请求开始 ===")
    
    try:
        # 检查文件
        if not file.filename:
            logger.error("未选择文件")
            return {"error": "未选择文件"}
        
        logger.info(f"接收文件: {file.filename}, 类型: {file.content_type}")
        
        # 读取文件
        contents = await file.read()
        if len(contents) == 0:
            logger.error("文件内容为空")
            return {"error": "文件内容为空"}
            
        logger.info(f"文件大小: {len(contents)} 字节")
        
        # 处理图片
        image = Image.open(io.BytesIO(contents))
        width, height = image.size
        logger.info(f"图片尺寸: {width}x{height}")
        
        # OCR识别
        try:
            text = pytesseract.image_to_string(image, lang='chi_sim+eng')
            logger.info("使用中英文混合识别")
        except Exception as lang_error:
            logger.warning(f"中文识别失败: {lang_error}，尝试英文识别")
            text = pytesseract.image_to_string(image, lang='eng')
        
        # 清理结果
        text = re.sub(r'\n\s*\n', '\n', text).strip()
        logger.info(f"识别结果字符数: {len(text)}")
        
        if not text:
            return {"error": "未识别到文字"}
        
        return {
            "text": text,
            "filename": file.filename,
            "status": "success",
            "image_size": f"{width}x{height}"
        }
        
    except Exception as e:
        logger.error(f"OCR处理失败: {str(e)}")
        return {"error": f"识别失败: {str(e)}"}

# 方法2：备用接口（base64格式）
@app.post("/ocr/extract-text-base64")
async def extract_text_from_image_base64(data: dict):
    """通过base64数据提取文字"""
    try:
        image_base64 = data.get("image", "")
        if not image_base64:
            return {"error": "未提供图片数据"}
        
        # 处理base64数据
        if "," in image_base64:
            image_base64 = image_base64.split(",")[1]
        
        image_data = base64.b64decode(image_base64)
        image = Image.open(io.BytesIO(image_data))
        
        # OCR识别
        text = pytesseract.image_to_string(image, lang='chi_sim+eng')
        text = re.sub(r'\n\s*\n', '\n', text).strip()
        
        return {
            "text": text,
            "status": "success"
        }
        
    except Exception as e:
        return {"error": f"识别失败: {str(e)}"}

# 其他API路由保持不变...
@app.post("/notes/", response_model=schemas_note.NoteResponse)
def create_note(note: schemas_note.NoteCreate, db: Session = Depends(get_db)):
    return crud_note.create_note(db=db, note=note)

@app.get("/notes/", response_model=list[schemas_note.NoteResponse])
def read_notes(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    notes = crud_note.get_notes(db, skip=skip, limit=limit)
    return notes

@app.get("/notes/{note_id}", response_model=schemas_note.NoteResponse)
def read_note(note_id: int, db: Session = Depends(get_db)):
    db_note = crud_note.get_note(db, note_id=note_id)
    if db_note is None:
        raise HTTPException(status_code=404, detail="笔记未找到")
    return db_note

@app.put("/notes/{note_id}", response_model=schemas_note.NoteResponse)
def update_note(note_id: int, note: schemas_note.NoteUpdate, db: Session = Depends(get_db)):
    db_note = crud_note.update_note(db, note_id=note_id, note=note)
    if db_note is None:
        raise HTTPException(status_code=404, detail="笔记未找到")
    return db_note

@app.delete("/notes/{note_id}")
def delete_note(note_id: int, db: Session = Depends(get_db)):
    success = crud_note.delete_note(db, note_id=note_id)
    if not success:
        raise HTTPException(status_code=404, detail="笔记未找到")
    return {"message": "笔记删除成功"}

@app.get("/search/")
def search_notes(q: str, db: Session = Depends(get_db)):
    return crud_note.search_notes(db, query=q)

@app.post("/ai/suggest-tags")
async def suggest_tags(request: dict):
    content = request.get("content", "")
    
    suggested_tags = []
    keywords = {
        "工作": ["会议", "项目", "任务", "deadline", "汇报", "工作", "办公"],
        "学习": ["教程", "笔记", "学习", "研究", "读书", "课程", "教育"],
        "技术": ["编程", "代码", "Python", "JavaScript", "开发", "技术", "算法"],
        "生活": ["购物", "旅行", "美食", "运动", "娱乐", "生活", "日常"],
        "想法": ["思考", "想法", "灵感", "创意", "计划", "目标"],
        "重要": ["重要", "紧急", "必须", "关键", "优先"]
    }
    
    content_lower = content.lower()
    for category, words in keywords.items():
        if any(word in content_lower for word in words):
            suggested_tags.append(category)
    
    if not suggested_tags:
        suggested_tags = ["未分类", "笔记"]
    
    unique_tags = list(set(suggested_tags))
    return {"tags": unique_tags[:5]}

if __name__ == "__main__":
    import uvicorn
    print("正在启动服务器...")
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")