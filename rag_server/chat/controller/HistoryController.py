from chat.service import HistoryService
from fastapi import APIRouter
from chat.entity.Historyinfo import HistoryInfo

history_router = APIRouter()

# 查询对话的历史记录 --- 只查询当前登录用户和父节点 (parent_id=0)
@history_router.get("/queryHistoryByEmail")
def query_history_by_email(email):
    return HistoryService.query_history_by_email(email)

# 根据选择的历史对话id查询全部对话记录
@history_router.get("/queryHistoryAllById")
def query_history_all_by_id(historyId):
    return HistoryService.query_history_all_by_id(historyId)

# 保存对话结果
@history_router.post("/saveChatResult")
def save_chat_result(historyInfo: HistoryInfo):
    return HistoryService.save_chat_result(
        historyInfo.question,
        historyInfo.answer,
        historyInfo.parentId,
        historyInfo.email
    )

# 删除历史记录（同时删除所有子记录）
@history_router.delete("/deleteHistory")
def delete_history(historyId: int, email: str):
    return HistoryService.delete_history(historyId, email)