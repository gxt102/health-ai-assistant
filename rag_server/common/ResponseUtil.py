import json
from langchain_core.messages import AIMessage, ToolMessage


def response_util(response):
    # 调用模型后的响应结果是一个字典，我们需要提取的就是字典中最后一个AIMessage的content的内容 --- 响应结果
    messages = response.get("messages", [])
    if not messages:
        return {"code": 500, "msg": "没有消息"}

    try:
        # 从后往前遍历，找到最后一个有内容的AIMessage
        for msg in reversed(messages):
            if isinstance(msg, AIMessage) and msg.content:
                content = msg.content
                # 尝试解析JSON
                try:
                    parsed = json.loads(content)
                    # 如果是字典且包含code字段，直接返回
                    if isinstance(parsed, dict) and "code" in parsed:
                        return parsed
                    # 如果是字典但没有code字段，添加code
                    if isinstance(parsed, dict):
                        return {"code": 200, "data": parsed}
                    # 如果是其他类型，包装返回
                    return {"code": 200, "data": parsed}
                except json.JSONDecodeError:
                    # 不是JSON，直接返回文本
                    return {"code": 200, "msg": content}

        # 如果没有AIMessage，检查是否有ToolMessage
        for msg in reversed(messages):
            if isinstance(msg, ToolMessage) and msg.content:
                return {"code": 200, "msg": "操作成功"}

        return {"code": 500, "msg": "没有有效响应内容"}

    except Exception as e:
        print(f"ResponseUtil解析错误: {e}")
        return {"code": 500, "msg": f"响应解析失败: {str(e)}"}