# 这里的方法就是通过智能体agent对象来完成：基于配置LLM完成的
# 1、问题的识别---拆解任务---总图识别
# 2、判定是否需要调用工具
# 3、如果要调用工具，调用哪一个工具或哪几个工具
# 4、如果不需要调工具，直接通过LLM输出结果

from common import ResponseUtil
from users.dao.UsersDao import UsersDao


class UsersService:
    """用户业务逻辑层"""

    @staticmethod
    def send_email(username, agent):
        """发送验证码"""
        try:
            response = agent.invoke({
                "messages": [
                    {"role": "user", "content": f"请帮我给用户{username}发送验证码"}
                ]
            })
            result = ResponseUtil.response_util(response)
            # 如果result中没有code，添加默认值
            if "code" not in result:
                result["code"] = 200
            return result
        except Exception as e:
            print(f"send_email错误: {e}")
            return {
                "code": 500,
                "msg": f"发送验证码失败: {str(e)}"
            }

    @staticmethod
    def verify_code(receiver, code, agent):
        """验证验证码"""
        try:
            response = agent.invoke({
                "messages": [
                    {"role": "user", "content": f"验证验证码，邮箱号为{receiver}，验证码为{code}"}
                ]
            })
            result = ResponseUtil.response_util(response)
            if "code" not in result:
                result["code"] = 200
            return result
        except Exception as e:
            print(f"verify_code错误: {e}")
            return {
                "code": 500,
                "msg": f"验证验证码失败: {str(e)}"
            }

    @staticmethod
    def register(username: str, email: str) -> dict:
        """
        用户注册
        1. 检查用户名是否已存在
        2. 检查邮箱是否已存在
        3. 插入新用户
        """
        try:
            # 1. 检查用户名是否已存在
            existing_user = UsersDao.find_by_username(username)
            if existing_user:
                return {
                    "code": 400,
                    "msg": "用户名已被注册，请更换用户名"
                }

            # 2. 检查邮箱是否已存在
            existing_email = UsersDao.find_by_email(email)
            if existing_email:
                return {
                    "code": 400,
                    "msg": "邮箱已被注册，请使用其他邮箱"
                }

            # 3. 插入新用户
            user_id = UsersDao.insert_user(username, email)
            if user_id:
                return {
                    "code": 200,
                    "msg": "注册成功",
                    "data": {
                        "user_id": user_id,
                        "username": username,
                        "email": email
                    }
                }
            else:
                return {
                    "code": 500,
                    "msg": "注册失败，请稍后重试"
                }
        except Exception as e:
            print(f"register错误: {e}")
            return {
                "code": 500,
                "msg": f"注册异常: {str(e)}"
            }

    @staticmethod
    def logout() -> dict:
        """退出登录（后端无需特殊处理，由前端清除SessionStorage）"""
        return {
            "code": 200,
            "msg": "退出登录成功"
        }