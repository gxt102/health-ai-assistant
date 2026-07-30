import json
import time

from fastapi import APIRouter, Request
from starlette.responses import StreamingResponse

from chat.service import ChatService

chat_router = APIRouter()

# 流式输出---非agent版本
@chat_router.get("/chatNoAgentStream")
def chat_no_agent_stream(question: str):
    # 获取结果
    result = ChatService.chat_no_agent_stream(question)

    # 在项目中我们使用SSE来完成流式调用，服务器返回流式数据的时候需要满足：
    # 1. 响应头中包含Content-Type: text/event-stream
    # 2. 响应体中包含数据，并且数据格式为：data: <数据>\n\n
    # 3. 还需要设置响应结束的标识：data: [DONE]\n\n

    # 为了便于客户端的解析，我们直接把数据转为json返回
    def generator(result):
        for chunk in result:
            yield f"data: {json.dumps({"content":chunk})}\n\n"
            time.sleep(0.05)
        yield f"data:{json.dumps({"content":"[DONE]"})}\n\n"

    return StreamingResponse(
        content=generator(result),
        media_type="text/event-stream",  # 流式输出文本内容
    )