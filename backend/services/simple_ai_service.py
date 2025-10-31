import os
import requests
import json
from langchain_community.llms import Tongyi

class SimpleAIService:
    def __init__(self):
        self.llm = Tongyi(model_name="qwen-turbo")
        self.api_key = os.getenv('DASHSCOPE_API_KEY')
        
        # 存储笔记内容的简单内存存储（暂时替代向量数据库）
        self.notes_store = []
    
    def add_note_to_store(self, note_id: int, title: str, content: str, tags: str = ""):
        """将笔记添加到内存存储"""
        try:
            note_info = {
                "note_id": note_id,
                "title": title,
                "content": content,
                "tags": tags
            }
            self.notes_store.append(note_info)
            print(f"✅ 成功添加笔记 {note_id} 到内存存储")
            return True
        except Exception as e:
            print(f"❌ 添加笔记失败: {e}")
            return False
    
    def generate_summary(self, content: str, max_length: int = 100) -> str:
        """生成笔记摘要"""
        try:
            prompt = f"请为以下内容生成一个简洁的摘要（不超过{max_length}字）:\n\n{content}"
            response = self.llm.invoke(prompt)
            return response.strip()
        except Exception as e:
            print(f"生成摘要失败: {e}")
            return f"摘要: {content[:50]}..." if len(content) > 50 else f"摘要: {content}"
    
    def ask_question(self, question: str) -> str:
        """基于所有笔记内容回答问题"""
        try:
            if not self.notes_store:
                return "还没有任何笔记，请先创建一些笔记。"
            
            # 构建上下文
            context = "以下是我的笔记内容：\n"
            for note in self.notes_store:
                context += f"- 标题: {note['title']}\n"
                context += f"  内容: {note['content']}\n"
                if note['tags']:
                    context += f"  标签: {note['tags']}\n"
                context += "\n"
            
            prompt = f"{context}\n问题: {question}\n请根据上面的笔记内容回答:"
            
            response = self.llm.invoke(prompt)
            return response.strip()
            
        except Exception as e:
            print(f"问答失败: {e}")
            return "抱歉，暂时无法回答这个问题"
    
    def search_similar_notes(self, query: str):
        """搜索相关的笔记（基于关键词匹配）"""
        try:
            results = []
            for note in self.notes_store:
                # 简单的关键词匹配
                if (query.lower() in note['title'].lower() or 
                    query.lower() in note['content'].lower() or 
                    query.lower() in (note['tags'] or "").lower()):
                    results.append(note)
            
            return results
        except Exception as e:
            print(f"搜索失败: {e}")
            return []

# 创建全局AI服务实例
simple_ai_service = SimpleAIService()