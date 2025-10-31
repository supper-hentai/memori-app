import os
from langchain_community.llms import Tongyi
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
import chromadb

class AIService:
    def __init__(self):
        # 初始化大语言模型
        self.llm = Tongyi(model_name="qwen-turbo")
        
        # 初始化嵌入模型
        self.embeddings = DashScopeEmbeddings(
            model="text-embedding-v1",
            dashscope_api_key=os.getenv('DASHSCOPE_API_KEY')
        )
        
        # 初始化向量数据库 - 修复编码问题
        self.persist_directory = "./chroma_db"
        
        # 创建Chromadb客户端，设置正确的编码
        client_settings = chromadb.config.Settings(
            persist_directory=self.persist_directory,
            anonymized_telemetry=False,
            allow_reset=True,
        )
        
        self.vectorstore = Chroma(
            persist_directory=self.persist_directory,
            embedding_function=self.embeddings,
            client_settings=client_settings
        )
        
        # 文本分割器 - 针对中文优化
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50,
            separators=["\n\n", "\n", "。", "！", "？", "；", "，", "、", " "]
        )
    
    def add_note_to_vectorstore(self, note_id: int, title: str, content: str, tags: str = ""):
        """将笔记添加到向量数据库"""
        try:
            # 准备文档内容 - 确保使用UTF-8编码
            full_content = f"标题: {title}\n标签: {tags}\n内容: {content}"
            
            # 分割文本
            texts = self.text_splitter.split_text(full_content)
            
            # 创建文档对象
            documents = [
                Document(
                    page_content=text,
                    metadata={
                        "note_id": note_id, 
                        "title": title, 
                        "tags": tags,
                        "source": "note"
                    }
                ) for text in texts
            ]
            
            # 添加到向量数据库
            if documents:
                self.vectorstore.add_documents(documents)
                print(f"✅ 成功添加笔记 {note_id} 到向量数据库")
                return True
            else:
                print("⚠️ 没有文档可添加")
                return False
            
        except Exception as e:
            print(f"❌ 添加笔记到向量数据库失败: {e}")
            # 打印更详细的错误信息
            import traceback
            traceback.print_exc()
            return False
    
    def generate_summary(self, content: str, max_length: int = 100) -> str:
        """生成笔记摘要"""
        try:
            prompt = f"请为以下内容生成一个简洁的摘要（不超过{max_length}字）:\n\n{content}"
            response = self.llm.invoke(prompt)
            return response.strip()
        except Exception as e:
            print(f"生成摘要失败: {e}")
            return "摘要生成失败"
    
    def ask_question(self, question: str) -> str:
        """基于所有笔记内容回答问题"""
        try:
            # 创建检索式问答链
            qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",
                retriever=self.vectorstore.as_retriever(search_kwargs={"k": 3})
            )
            
            response = qa_chain.run(question)
            return response.strip()
            
        except Exception as e:
            print(f"问答失败: {e}")
            return "抱歉，暂时无法回答这个问题"
    
    def search_similar_notes(self, query: str, k: int = 3):
        """搜索相似的笔记"""
        try:
            similar_docs = self.vectorstore.similarity_search(query, k=k)
            return similar_docs
        except Exception as e:
            print(f"搜索相似笔记失败: {e}")
            return []

# 创建全局AI服务实例
ai_service = AIService()