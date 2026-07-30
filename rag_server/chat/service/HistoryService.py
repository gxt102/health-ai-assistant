from chat.dao import HistoryDao


# 查询对话的历史记录 -- 只查询当前登录用户
def query_history_by_email(email):
    result = HistoryDao.query_history_by_email(email)

    # 定义保存数据的列表
    data_list = []


    for item in result:
        data_list.append(
            {
                "id": item["history_id"],
                "title": item["question"],
                "time": item["create_time"].strftime("%Y-%m-%d %H:%M:%S"),
            }
        )
    return {
        "code": 200,
        "msg": "查询成功",
        "data": data_list
    }


# 根据选择的历史对话id查询全部对话记录
def query_history_all_by_id(history_id):
    result = HistoryDao.query_history_all_by_id(history_id)
    data_list = []
    # 用set记录已经添加过的用户问题
    seen_questions = set()

    for item in result:
        # 每条记录都包含用户问题和AI回复
        # 先添加用户问题
        if item["question"] and item["question"].strip():
            question_text = item["question"].strip()
            # 只有没添加过的问题才添加
            if question_text not in seen_questions:
                data_list.append({
                    "role": "user",
                    "content": item["question"]
                })
                seen_questions.add(question_text)
        # 再添加AI回复
        if item["answer"] and item["answer"].strip() and not item["answer"].startswith('AI正在生成回复'):
            data_list.append({
                "role": "assistant",
                "content": item["answer"]
            })
    return {
        "code": 200,
        "msg": "查询成功",
        "data": data_list
    }


# 保存对话结果，返回新增的ID
def save_chat_result(question, answer, parent_id, email):
    # 如果答案是占位消息，不保存
    if answer and 'AI正在生成回复' in answer:
        return {
            "code": 200,
            "msg": "保存成功（跳过占位消息）"
        }

    new_id = HistoryDao.save_chat_result(question, answer, parent_id, email)
    if new_id:
        return {
            "code": 200,
            "msg": "保存成功",
            "data": {"history_id": new_id}  # 返回新增的ID
        }
    return {
        "code": 500,
        "msg": "保存失败"
    }


# 删除历史记录（同时删除所有子记录）
def delete_history(history_id, email):
    flag = HistoryDao.delete_history(history_id, email)
    if flag:
        return {
            "code": 200,
            "msg": "删除成功"
        }
    return {
        "code": 500,
        "msg": "删除失败"
    }