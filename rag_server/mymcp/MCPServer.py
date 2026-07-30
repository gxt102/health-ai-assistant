# 导入pymysql
import pymysql
# 导入fastmcp
from fastmcp import FastMCP
import random
from email.mime.text import MIMEText
import smtplib
import redis
import os
from langchain_neo4j import Neo4jGraph
# 导入天气工具
from utils.WeatherUtil import WeatherUtil

# 创建FastMCP实例
mcp = FastMCP()


# 查询MySQL数据库数据的工具
@mcp.tool(   #配置MCP的工具
    name="find_email",
    description="根据用户信息查询出对应的邮箱号信息",
)
async def find_email(sql: str, params: tuple = None) -> dict:  #工具的定义【一个工具对应一个函数】 必须是异步的
    # 处理 params 参数，兼容多种格式
    if params is None:
        params = ()
    elif isinstance(params, str):
        # 如果是字符串，尝试解析（处理 Agent 传递的 '("ydn",)' 格式）
        try:
            import ast
            parsed = ast.literal_eval(params)
            if isinstance(parsed, (tuple, list)):
                params = tuple(parsed)
            else:
                params = (parsed,)
        except:
            params = (params,)
    elif isinstance(params, list):
        params = tuple(params)

    # 执行SQL语句---只可以做查询，不可以做增删改
    if not sql.strip().lower().startswith("select"):
        # FastMCP 2.x 格式
        return {
            "content": [
                {"type": "text", "text": "只可以执行查询语句，不可以执行增删改语句"}
            ],
            "structured_content": {
                "result": "只可以执行查询语句"
            }
        }

    # 执行操作
    try:
        # 获取数据库的连接对象
        conn = pymysql.connect(
            host="localhost",
            port=3306,
            user="root",
            password=os.getenv("DB_PASSWORD"),
            database="suse_agent",
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
        )

        # 创建游标对象
        cur = conn.cursor()

        # 执行SQL语句
        cur.execute(sql, params)

        # 获取结果
        result = cur.fetchall()

        # 关闭连接
        cur.close()
        conn.close()

        #  FastMCP 2.x 格式
        return {
            "content": [
                {"type": "text", "text": f"查询成功，找到 {len(result)} 条记录"}
            ],
            "structured_content": {
                "result": result,
                "count": len(result)
            }
        }
    except Exception as e:
        #  FastMCP 2.x 格式
        return {
            "content": [
                {"type": "text", "text": f"查询失败: {str(e)}"}
            ],
            "structured_content": {
                "error": str(e)
            }
        }


# 发送邮件工具
@mcp.tool(
    name="send_email",
    description="给指定的邮箱发送登陆的验证码"
)
async def send_email(receiver: str) -> dict:  # receiver: 邮件接收方
    # 随机生成4位数验证码
    code = ""
    for i in range(4):
        code += str(int(random.random() * 10))

    # 定义邮件发送方的信息
    sender = os.getenv("MAIL_USERNAME")
    password = os.getenv("MAIL_PASSWORD")
    # 定义邮件发送内容
    subject = "登录验证码"
    content = f"您的登陆验证码是：{code}，过期时间为60s。"
    # 创建邮件对象---把需要发送的内容都包装在对象中
    message = MIMEText(content, _subtype="plain", _charset="utf-8")
    # 向message中添加邮件发送方、接收方、邮件主题
    message["From"] = sender
    message["To"] = receiver
    message["Subject"] = subject

    # 创建邮件发送服务配置
    smtp_server = "smtp.qq.com"
    smtp_port = 587

    try:
        # 创建邮件发送服务对象
        server = smtplib.SMTP(smtp_server, smtp_port)
        # 开启邮件发送服务（TLS加密）
        server.starttls()
        # 登陆邮件发送服务---发送方的一个信息验证
        server.login(sender, password)
        # 发送邮件
        server.sendmail(sender, receiver, message.as_string())
        # 关闭邮件发送服务
        server.quit()

        # 把code存入redis并且设置过期时间为60s
        r = redis.Redis(
            host="localhost",
            port=6379,
            db=0,
            decode_responses=True,
            protocol=2
        )
        # 把code存入redis，参数：1.key 2.value 3.过期时间
        r.set(receiver, code, ex=60)
        # 关闭redis连接
        r.close()

        # 返回成功（FastMCP 2.x 格式）
        return {
            "content": [
                {"type": "text", "text": "发送成功"}
            ],
            "structured_content": {
                "result": "发送成功"
            }
        }
    except Exception as e:
        return {
            "content": [
                {"type": "text", "text": f"发送失败: {str(e)}"}
            ],
            "structured_content": {
                "error": str(e)
            }
        }


# 验证验证码工具
@mcp.tool(
    name="verify_code",
    description="验证用户输入的验证码是否正确"
)
async def verify_code(receiver: str, code: str) -> dict:  # receiver: 邮件接收方; code: 用户输入的验证码
    try:
        # 创建redis的连接对象
        r = redis.Redis(
            host="localhost",  # redis的IP地址
            port=6379,  # redis的端口号
            db=0,  # redis的库的索引值, 0-15
            decode_responses=True,  # 获取redis的返回结果, 返回的是字节对象, 需要解码
            protocol=2  # 协议版本
        )

        # 获取redis中存储的code
        redis_code = r.get(receiver)  # 注意：r.get 是同步方法，不需要 await

        # 判断code是否相等
        if redis_code is None:
            return {
                "content": [
                    {"type": "text", "text": "验证码已过期或不存在"}
                ],
                "structured_content": {
                    "result": "验证码已过期或不存在"
                }
            }

        if redis_code == code:
            # 验证成功后删除验证码（防止重复使用）
            r.delete(receiver)
            r.close()
            return {
                "content": [
                    {"type": "text", "text": "验证成功"}
                ],
                "structured_content": {
                    "result": "验证成功"
                }
            }
        else:
            r.close()
            return {
                "content": [
                    {"type": "text", "text": "验证失败，验证码错误"}
                ],
                "structured_content": {
                    "result": "验证失败"
                }
            }
    except Exception as e:
        return {
            "content": [
                {"type": "text", "text": f"验证异常: {str(e)}"}
            ],
            "structured_content": {
                "error": str(e)
            }
        }


# Neo4j 查询工具
@mcp.tool(
    name="find_data",
    description="查询 Neo4j 图数据库中的医疗知识",
)
async def find_data(cypher: str) -> dict:
    """
    执行 Cypher 查询语句，返回结果
    Returns:
        查询结果
    """
    try:
        graph = Neo4jGraph(
            url="bolt://127.0.0.1:7687",
            username="neo4j",
            password=os.getenv("NEO4J_PASSWORD"),
            database="neo4j",
        )
        result = graph.query(cypher)

        if result:
            return {
                "content": [
                    {"type": "text", "text": f"查询成功，找到 {len(result)} 条记录"}
                ],
                "structured_content": {
                    "result": result,
                    "count": len(result)
                }
            }
        else:
            return {
                "content": [
                    {"type": "text", "text": "未查询到相关数据"}
                ],
                "structured_content": {
                    "result": [],
                    "count": 0
                }
            }
    except Exception as e:
        return {
            "content": [
                {"type": "text", "text": f"查询失败: {str(e)}"}
            ],
            "structured_content": {
                "error": str(e)
            }
        }


# 天气查询工具
@mcp.tool(
    name="query_weather",
    description="查询指定城市的实时天气信息，包括天气状况、温度、风向、风力、湿度等"
)
async def query_weather(city: str) -> dict:
    """
    查询城市实时天气
    """
    try:
        result = WeatherUtil.get_current_weather(city)

        if result.get("success"):
            # 格式化天气信息
            weather_text = (
                f" 城市：{result.get('city')}\n"
                f" 天气：{result.get('weather')}\n"
                f" 温度：{result.get('temperature')}℃\n"
                f" 风向：{result.get('wind_direction')}\n"
                f" 风力：{result.get('wind_power')}级\n"
                f" 湿度：{result.get('humidity')}%\n"
                f" 更新时间：{result.get('report_time')}"
            )
            return {
                "content": [
                    {"type": "text", "text": weather_text}
                ],
                "structured_content": {
                    "result": "查询成功",
                    "city": result.get("city"),
                    "weather": result.get("weather"),
                    "temperature": result.get("temperature"),
                    "humidity": result.get("humidity"),
                }
            }
        else:
            return {
                "content": [
                    {"type": "text", "text": f"查询失败：{result.get('msg')}"}
                ],
                "structured_content": {
                    "error": result.get("msg")
                }
            }
    except Exception as e:
        return {
            "content": [
                {"type": "text", "text": f"天气查询异常: {str(e)}"}
            ],
            "structured_content": {
                "error": str(e)
            }
        }


@mcp.tool(
    name="query_forecast",
    description="查询指定城市未来3天的天气预报，包括每天的天气、温度、风向等信息"
)
async def query_forecast(city: str) -> dict:
    """
    查询城市未来3天天气预报
    """
    try:
        result = WeatherUtil.get_forecast_weather(city)

        if result.get("success"):
            forecasts = result.get("forecasts", [])
            forecast_text = f" {result.get('city')} 未来3天天气预报：\n\n"

            for day in forecasts:
                forecast_text += (
                    f" {day.get('date')}\n"
                    f"   白天：{day.get('dayweather')}  {day.get('daytemp')}℃\n"
                    f"   夜间：{day.get('nightweather')}  {day.get('nighttemp')}℃\n"
                    f"   风向：{day.get('daywind')}\n"
                    f"   风力：{day.get('daypower')}级\n\n"
                )

            return {
                "content": [
                    {"type": "text", "text": forecast_text}
                ],
                "structured_content": {
                    "result": "查询成功",
                    "city": result.get("city"),
                    "forecasts": forecasts
                }
            }
        else:
            return {
                "content": [
                    {"type": "text", "text": f"查询失败：{result.get('msg')}"}
                ],
                "structured_content": {
                    "error": result.get("msg")
                }
            }
    except Exception as e:
        return {
            "content": [
                {"type": "text", "text": f"天气预报查询异常: {str(e)}"}
            ],
            "structured_content": {
                "error": str(e)
            }
        }



# 驾车路线规划工具
@mcp.tool(
    name="route_planning",
    description="规划驾车路线，计算两个地点之间的驾车距离和预计时间。支持城市内和城市间的路线规划。"
)
async def route_planning(origin: str, destination: str, strategy: int = 0) -> dict:
    """
    驾车路线规划工具

    Args:
        origin: 起点地址，如：北京天安门、上海人民广场
        destination: 终点地址，如：北京颐和园、上海东方明珠
        strategy: 路线策略，默认0为速度优先
            0: 速度优先（时间最短）
            1: 费用优先（不走高速）
            2: 距离优先
            3: 速度优先（不走快速路）
            4: 躲避拥堵

    Returns:
        包含路线信息的字典
    """
    try:
        from utils.RouteUtil import RouteUtil
        result = RouteUtil.get_driving_route(origin, destination, strategy)

        if result.get("success"):
            routes = result.get("routes", [])
            if routes:
                # 取第一条路线作为主要推荐
                main_route = routes[0]

                # 格式化输出
                route_text = f" 驾车路线规划结果：\n\n"
                route_text += f" 起点：{result.get('origin_formatted')}\n"
                route_text += f" 终点：{result.get('destination_formatted')}\n"
                route_text += f"\n 推荐路线：\n"
                route_text += f"  ├─ 距离：{main_route.get('distance_text')}\n"
                route_text += f"  ├─ 预计时间：{main_route.get('duration_text')}\n"
                route_text += f"  ├─ 红绿灯：{main_route.get('traffic_lights')} 个\n"
                route_text += f"  └─ 过路费：{main_route.get('toll')} 元\n"

                # 添加导航指引
                steps = main_route.get("steps", [])
                if steps:
                    route_text += f"\n 导航指引（前5步）：\n"
                    for i, step in enumerate(steps[:5], 1):
                        route_text += f"  {i}. {step.get('instruction')}\n"
                    if len(steps) > 5:
                        route_text += f"  ... 还有 {len(steps) - 5} 步\n"

                # 如果有多条路线，简要列出
                if len(routes) > 1:
                    route_text += f"\n 备选方案：\n"
                    for idx, route in enumerate(routes[1:4], 2):  # 最多显示3条备选
                        route_text += f"  方案{idx}：{route.get('distance_text')}，{route.get('duration_text')}\n"

                return {
                    "content": [
                        {"type": "text", "text": route_text}
                    ],
                    "structured_content": {
                        "result": "查询成功",
                        "origin": result.get("origin"),
                        "destination": result.get("destination"),
                        "origin_formatted": result.get("origin_formatted"),
                        "destination_formatted": result.get("destination_formatted"),
                        "routes": routes,
                        "total_count": len(routes)
                    }
                }
            else:
                return {
                    "content": [
                        {"type": "text", "text": "未找到可用的驾车路线"}
                    ],
                    "structured_content": {
                        "error": "未找到可用的驾车路线"
                    }
                }
        else:
            return {
                "content": [
                    {"type": "text", "text": f"路线规划失败：{result.get('msg')}"}
                ],
                "structured_content": {
                    "error": result.get("msg")
                }
            }
    except Exception as e:
        return {
            "content": [
                {"type": "text", "text": f"路线规划异常: {str(e)}"}
            ],
            "structured_content": {
                "error": str(e)
            }
        }




# 配置MCP服务器的启动
if __name__ == '__main__':
    mcp.run(
        transport="http",
        host="localhost",
        port=9000,
        path="/mcp",
        show_banner=False
    )