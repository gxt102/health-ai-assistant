#导入FastAPI
from fastapi import FastAPI
import uvicorn
# 导入路由
from users.controller.UsersController import users_router
from chat.controller.ChatController import chat_router
from chat.controller.HistoryController import history_router
#导入异步上下文管理器
from contextlib import asynccontextmanager
from ai import LoadAgent
from fastapi.middleware.cors import CORSMiddleware
"""
   fastapi启动和关闭执行，函数中yield之前的代码在启动的时候执行，之后的代码在关闭的时候执行
"""

# fastapi 启动和关闭执行
@asynccontextmanager
async def on_start(app: FastAPI):
    #向fastapi对象中的state属性里面设置一个值---agent对象
    app.state.agent=LoadAgent.load_agent()
    print("FastAPI服务器启动了，创建了agent对象")
    print(app.state.agent)
    yield
    #关闭agent对象
    app.state.agent=None
    print("FastAPI服务器启动了，关闭了agent对象")


# 创建FastAPI实例---对象
app = FastAPI(lifespan=on_start)
# 注册子路由 include_router 方法
app.include_router(users_router, prefix="/users", tags=["users"])
app.include_router(chat_router, prefix="/chat", tags=["chat"])
app.include_router(history_router, prefix="/history", tags=["history"])
# 配置跨域请求


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8080"],  # 允许的来源
    allow_credentials=True,  # 允许携带cookie
    allow_methods=["*"],  # 允许的请求方法
    allow_headers=["*"],  # 允许的请求头
)


# 配置FastAPI项目启动 --- 这里的启动是运行整个服务器项目
if __name__ == '__main__':
    uvicorn.run(
        app="main:app",  # 启动的FastAPI实例
        host="localhost",  # 启动的IP地址
        port=8000,  # 启动的端口号
        reload=False,  # 不允许重新加载
    )