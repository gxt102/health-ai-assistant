from fastapi import APIRouter, Request
from users.service import UsersService
from pydantic import BaseModel

# 定义请求体模型
class SendEmailRequest(BaseModel):
    username: str

class VerifyCodeRequest(BaseModel):
    receiver: str
    code: str

class RegisterRequest(BaseModel):
    username: str
    email: str

users_router = APIRouter()


@users_router.post("/sendEmail")
def send_email(data: SendEmailRequest, request: Request):
    agent = request.app.state.agent
    return UsersService.send_email(data.username, agent)


@users_router.post("/verifyCode")
def verify_code(data: VerifyCodeRequest, request: Request):
    agent = request.app.state.agent
    return UsersService.verify_code(data.receiver, data.code, agent)


@users_router.post("/register")
def register(data: RegisterRequest):
    """
    用户注册接口
    检查用户名和邮箱是否唯一，然后插入新用户
    """
    return UsersService.register(data.username, data.email)


@users_router.post("/logout")
def logout():
    """
    退出登录接口
    """
    return UsersService.logout()