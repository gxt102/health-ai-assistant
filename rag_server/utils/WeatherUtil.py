import requests
import os


class WeatherUtil:


    # 高德地图API Key（从环境变量读取）
    AMAP_KEY = os.getenv("AMAP_KEY")

    # API地址
    GEO_URL = "https://restapi.amap.com/v3/geocode/geo"
    WEATHER_URL = "https://restapi.amap.com/v3/weather/weatherInfo"

    @classmethod
    def get_city_code(cls, city_name: str) -> str:
        """
        根据城市名称获取城市编码adcode
        """
        try:
            params = {
                "key": cls.AMAP_KEY,
                "address": city_name,
                "output": "json"
            }
            response = requests.get(cls.GEO_URL, params=params, timeout=10)
            data = response.json()

            if data.get("status") == "1" and data.get("geocodes"):
                return data["geocodes"][0].get("adcode")
            return None
        except Exception as e:
            print(f"获取城市编码失败: {e}")
            return None

    @classmethod
    def get_current_weather(cls, city_name: str) -> dict:
        """
        查询实时天气
        Returns:
            天气数据字典
        """
        city_code = cls.get_city_code(city_name)
        if not city_code:
            return {
                "success": False,
                "msg": f"未找到城市: {city_name}"
            }

        try:
            params = {
                "key": cls.AMAP_KEY,
                "city": city_code,
                "extensions": "base",
                "output": "json"
            }
            response = requests.get(cls.WEATHER_URL, params=params, timeout=10)
            data = response.json()

            if data.get("status") == "1" and data.get("lives"):
                live = data["lives"][0]
                return {
                    "success": True,
                    "city": live.get("city", city_name),
                    "weather": live.get("weather", "未知"),
                    "temperature": live.get("temperature", "未知"),
                    "wind_direction": live.get("winddirection", "未知"),
                    "wind_power": live.get("windpower", "未知"),
                    "humidity": live.get("humidity", "未知"),
                    "report_time": live.get("reporttime", "未知"),
                }
            else:
                return {
                    "success": False,
                    "msg": data.get("info", "查询天气失败")
                }
        except Exception as e:
            return {
                "success": False,
                "msg": f"天气查询异常: {str(e)}"
            }

    @classmethod
    def get_forecast_weather(cls, city_name: str) -> dict:
        """
        查询未来3天天气预报
        Returns:
            天气预报数据字典
        """
        city_code = cls.get_city_code(city_name)
        if not city_code:
            return {
                "success": False,
                "msg": f"未找到城市: {city_name}"
            }

        try:
            params = {
                "key": cls.AMAP_KEY,
                "city": city_code,
                "extensions": "all",
                "output": "json"
            }
            response = requests.get(cls.WEATHER_URL, params=params, timeout=10)
            data = response.json()

            if data.get("status") == "1" and data.get("forecasts"):
                forecast = data["forecasts"][0]
                return {
                    "success": True,
                    "city": forecast.get("city", city_name),
                    "forecasts": forecast.get("casts", []),
                }
            else:
                return {
                    "success": False,
                    "msg": data.get("info", "查询天气预报失败")
                }
        except Exception as e:
            return {
                "success": False,
                "msg": f"天气预报查询异常: {str(e)}"
            }


if __name__ == '__main__':
    # 测试
    result = WeatherUtil.get_current_weather("北京")
    print(result)