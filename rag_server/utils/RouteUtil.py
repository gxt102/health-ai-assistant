import requests
import os
from dotenv import load_dotenv

load_dotenv()


class RouteUtil:
    """
    高德地图驾车路线规划工具类
    使用高德地图路径规划API实现驾车路线查询
    """

    # 高德地图API Key
    AMAP_KEY = os.getenv("AMAP_KEY")

    # API地址
    GEO_URL = "https://restapi.amap.com/v3/geocode/geo"  # 地理编码
    ROUTE_URL = "https://restapi.amap.com/v3/direction/driving"  # 驾车路径规划

    @classmethod
    def get_location(cls, address: str) -> dict:
        """
        根据地址获取经纬度坐标

        Args:
            address: 地址名称（如：北京天安门、上海东方明珠）

        Returns:
            {
                "success": True/False,
                "location": "经度,纬度",
                "formatted_address": "格式化地址",
                "msg": "错误信息"
            }
        """
        try:
            params = {
                "key": cls.AMAP_KEY,
                "address": address,
                "output": "json"
            }
            response = requests.get(cls.GEO_URL, params=params, timeout=10)
            data = response.json()

            if data.get("status") == "1" and data.get("geocodes"):
                geocode = data["geocodes"][0]
                return {
                    "success": True,
                    "location": geocode.get("location"),  # 经度,纬度
                    "formatted_address": geocode.get("formatted_address", address),
                    "adcode": geocode.get("adcode"),
                }
            else:
                return {
                    "success": False,
                    "msg": data.get("info", f"未找到地址: {address}")
                }
        except Exception as e:
            return {
                "success": False,
                "msg": f"地理编码请求异常: {str(e)}"
            }

    @classmethod
    def get_driving_route(cls, origin: str, destination: str, strategy: int = 0) -> dict:
        """
        查询驾车路线规划

        Args:
            origin: 起点地址
            destination: 终点地址
            strategy: 策略（0-10），默认0为速度优先
                0: 速度优先（时间最短）
                1: 费用优先（不走高速）
                2: 距离优先
                3: 速度优先（不走快速路）
                4: 躲避拥堵
                5: 多策略（同时返回多种方案）

        Returns:
            {
                "success": True/False,
                "origin": "起点地址",
                "destination": "终点地址",
                "routes": [
                    {
                        "distance": "距离（米）",
                        "duration": "预计时间（秒）",
                        "duration_text": "预计时间（中文）",
                        "distance_text": "距离（中文）",
                        "steps": [
                            {
                                "instruction": "导航指令",
                                "road": "道路名称",
                                "distance": "距离（米）",
                                "duration": "时间（秒）",
                                "orientation": "方向",
                            }
                        ],
                        "traffic_lights": "红绿灯数量",
                        "toll": "过路费（元）"
                    }
                ],
                "msg": "错误信息"
            }
        """
        # 获取起点和终点的经纬度
        origin_location = cls.get_location(origin)
        if not origin_location.get("success"):
            return {
                "success": False,
                "msg": f"起点解析失败: {origin_location.get('msg')}"
            }

        dest_location = cls.get_location(destination)
        if not dest_location.get("success"):
            return {
                "success": False,
                "msg": f"终点解析失败: {dest_location.get('msg')}"
            }

        # 调用高德驾车路线规划API
        try:
            params = {
                "key": cls.AMAP_KEY,
                "origin": origin_location.get("location"),
                "destination": dest_location.get("location"),
                "strategy": strategy,
                "output": "json",
                "extensions": "all"  # 返回详细数据
            }
            response = requests.get(cls.ROUTE_URL, params=params, timeout=15)
            data = response.json()

            if data.get("status") == "1":
                route_data = data.get("route", {})
                paths = route_data.get("paths", [])

                routes = []
                for path in paths:
                    # 解析步行距离和时间
                    steps = []
                    for step in path.get("steps", []):
                        steps.append({
                            "instruction": step.get("instruction", ""),
                            "road": step.get("road", ""),
                            "distance": step.get("distance", "0"),
                            "duration": step.get("duration", "0"),
                            "orientation": step.get("orientation", ""),
                            "toll_distance": step.get("toll_distance", "0"),
                        })

                    # 计算中文距离和时间
                    distance_m = float(path.get("distance", 0))
                    duration_s = float(path.get("duration", 0))

                    routes.append({
                        "distance": distance_m,
                        "duration": duration_s,
                        "duration_text": cls._format_duration(duration_s),
                        "distance_text": cls._format_distance(distance_m),
                        "steps": steps,
                        "traffic_lights": path.get("traffic_lights", "0"),
                        "toll": path.get("toll", "0"),
                        "restriction": path.get("restriction", "0"),
                    })

                return {
                    "success": True,
                    "origin": origin,
                    "destination": destination,
                    "origin_formatted": origin_location.get("formatted_address"),
                    "destination_formatted": dest_location.get("formatted_address"),
                    "routes": routes,
                    "total_count": len(routes)
                }
            else:
                return {
                    "success": False,
                    "msg": data.get("info", "路线规划失败")
                }
        except Exception as e:
            return {
                "success": False,
                "msg": f"路线规划请求异常: {str(e)}"
            }

    @classmethod
    def _format_duration(cls, seconds: float) -> str:
        """将秒数格式化为中文时间"""
        if seconds < 60:
            return f"{int(seconds)}秒"
        elif seconds < 3600:
            minutes = int(seconds / 60)
            return f"{minutes}分钟"
        else:
            hours = int(seconds / 3600)
            minutes = int((seconds % 3600) / 60)
            if minutes == 0:
                return f"{hours}小时"
            return f"{hours}小时{minutes}分钟"

    @classmethod
    def _format_distance(cls, meters: float) -> str:
        """将米数格式化为中文距离"""
        if meters < 1000:
            return f"{int(meters)}米"
        else:
            km = meters / 1000
            return f"{km:.1f}公里"


# 测试代码
if __name__ == '__main__':
    # 测试驾车路线规划
    result = RouteUtil.get_driving_route("北京天安门", "北京颐和园")
    print("=" * 60)
    print("驾车路线规划结果:")
    print("=" * 60)

    if result.get("success"):
        print(f"起点: {result.get('origin_formatted')}")
        print(f"终点: {result.get('destination_formatted')}")
        print(f"共找到 {result.get('total_count')} 条路线")
        print("-" * 60)

        for idx, route in enumerate(result.get("routes", []), 1):
            print(f"\n路线 {idx}:")
            print(f"  距离: {route.get('distance_text')}")
            print(f"  预计时间: {route.get('duration_text')}")
            print(f"  红绿灯: {route.get('traffic_lights')} 个")
            print(f"  过路费: {route.get('toll')} 元")

            print("  导航指引:")
            steps = route.get("steps", [])
            for i, step in enumerate(steps[:5], 1):  # 只显示前5步
                print(f"    {i}. {step.get('instruction')}")
            if len(steps) > 5:
                print(f"    ... 还有 {len(steps) - 5} 步")
    else:
        print(f"规划失败: {result.get('msg')}")