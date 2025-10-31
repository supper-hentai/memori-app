# test_env.py - 适配阿里云百炼
import os
from langchain_community.llms import Tongyi
from langchain.schema import HumanMessage

# 设置你的百炼API密钥
# 获取方式：登录阿里云百炼控制台 -> API密钥管理
os.environ['DASHSCOPE_API_KEY'] = 'sk-fa634e4438eb48ea85ab1778bc0ba18d'  # 替换成你的真实密钥

def test_bailian():
    try:
        # 初始化百炼的模型（使用通义千问）
        # 可选模型：qwen-turbo, qwen-plus, qwen-max 等
        llm = Tongyi(model_name="qwen-turbo")
        
        # 发送测试消息
        print("正在调用百炼API，请稍候...")
        response = llm.invoke("你好，请用一句话介绍你自己。")
        
        print("=" * 50)
        print("🎉 环境测试成功！")
        print("AI 回复：", response)
        print("=" * 50)
        
    except Exception as e:
        print("❌ 测试失败，错误信息：")
        print(f"错误类型：{type(e).__name__}")
        print(f"错误详情：{e}")

if __name__ == "__main__":
    test_bailian()