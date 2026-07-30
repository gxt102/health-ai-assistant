from ai import LoadAgent
from langchain_core.messages import AIMessage


# 流式输出 --- 使用智能体
def chat_no_agent_stream(question):
    """
    使用智能体处理用户问题，支持流式输出
    """
    # 加载智能体
    agent = LoadAgent.load_agent()

    # 调用智能体
    response = agent.invoke({
        "messages": [
            {"role": "user", "content": question}
        ]
    })

    # 从响应中提取 AI 的回答内容
    messages = response.get("messages", [])
    for msg in reversed(messages):
        if isinstance(msg, AIMessage) and msg.content:
            # 逐字返回（流式）
            for char in msg.content:
                yield char
            break
    else:
        yield "抱歉，我无法回答这个问题。"