# 导入MCP客户端封装的函数
from mymcp import MCPClient
from typing import Dict, Any, Union
import ast


# 在这里的工具定义函数中，需要通过函数描述文档来给agent说明这个工具中的信息、调用规则等【必须写】

# 查询MySQL数据库数据的工具
def find_email(sql: str, params: Union[str, tuple, list, None] = None) -> Dict[str, Any]:
    """
    根据用户名从数据库中查询对应的邮箱号信息

    数据库中有一张用户表 users，其结构信息如下：
    - user_id: 主键自增ID
    - username: 用户名
    - email: 邮箱号

    在通过用户名查询邮箱号信息的时候调用这个工具，这个工具只能够实现查询操作。

    Args:
        sql: SQL查询语句，如 'select * from users where username = %s'
        params: 查询参数，如 ('ydn',)

    Returns:
        包含查询结果的字典
    """
    # 处理 params 参数，兼容 Agent 传递的多种格式
    if params is None:
        params = ()
    elif isinstance(params, str):
        # 尝试解析字符串为元组或列表（处理 Agent 传递的 '("ydn",)' 格式）
        try:
            parsed = ast.literal_eval(params)
            if isinstance(parsed, (tuple, list)):
                params = tuple(parsed)
            else:
                params = (parsed,)
        except (ValueError, SyntaxError):
            # 如果解析失败，直接作为字符串元组
            params = (params,)
    elif isinstance(params, list):
        params = tuple(params)

    return MCPClient.call_mcp_tool(
        tool_name="find_email",
        sql=sql,
        params=params
    )


# 发送邮件的工具
def send_email(receiver: str) -> Dict[str, Any]:
    """
    给指定邮箱发送登录验证码

    Args:
        receiver: 接收方的邮箱地址

    Returns:
        包含发送结果的字典
    """
    return MCPClient.call_mcp_tool(
        tool_name="send_email",
        receiver=receiver
    )


# 验证验证码的工具
def verify_code(receiver: str, code: str) -> Dict[str, Any]:
    """
    验证用户输入的验证码是否正确

    Args:
        receiver: 接收方的邮箱号，作为redis查询的key
        code: 用户输入的验证码

    Returns:
        包含验证结果的字典
    """
    return MCPClient.call_mcp_tool(
        tool_name="verify_code",
        receiver=receiver,
        code=code
    )


def find_data(cypher: str) -> Dict[str, Any]:
    """
    查询 Neo4j 图数据库中的医疗知识

    Args:
        cypher: Cypher 查询语句，如 MATCH (d:Disease {name: '糖尿病'})-[:DISEASE_DISHES]->(di:Dishes) RETURN di.name AS dishes

    Returns:
        包含查询结果的字典
    """
    return MCPClient.call_mcp_tool(
        tool_name="find_data",
        cypher=cypher
    )


# 天气查询工具定义
def query_weather(city: str) -> Dict[str, Any]:
    """
    查询指定城市的实时天气信息

    Args:
        city: 城市名称，如：北京、上海、广州、深圳

    Returns:
        包含天气信息的字典，包括天气状况、温度、湿度、风向、风力等
    """
    return MCPClient.call_mcp_tool(
        tool_name="query_weather",
        city=city
    )


def query_forecast(city: str) -> Dict[str, Any]:
    """
    查询指定城市未来3天的天气预报

    Args:
        city: 城市名称，如：北京、上海、广州、深圳

    Returns:
        包含天气预报信息的字典，包括每天天气、温度、风向等
    """
    return MCPClient.call_mcp_tool(
        tool_name="query_forecast",
        city=city
    )


# 驾车规划路线的工具
def route_planning(origin: str, destination: str, strategy: int = 0) -> Dict[str, Any]:
    """
    规划驾车路线，计算两个地点之间的驾车距离和预计时间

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
    return MCPClient.call_mcp_tool(
        tool_name="route_planning",
        origin=origin,
        destination=destination,
        strategy=strategy
    )