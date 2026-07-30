from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

load_dotenv()  # 加载.env文件
def load_model():
    return ChatOpenAI(
        # 得到环境变量中的API-KEY
        api_key=os.getenv("DASHSCOPE_API_KEY"),
        # 设置模型调用的URL
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
        # 使用的模型名称 --- 白蝶模型
        model="deepseek-v4-flash",
        # 流式输出
        streaming=True
    )