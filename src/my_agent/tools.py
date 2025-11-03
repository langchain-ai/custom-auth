import os
import json
import time
import jwt
import requests
from datetime import datetime

import logging
import asyncio

from langchain_tavily import TavilySearch
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from dotenv import load_dotenv


load_dotenv(override=True)

# ✅ 创建Tavily搜索工具
search_tool = TavilySearch(max_results=5, topic="general")

# ✅创建Python代码执行工具
# Python代码执行工具结构化参数说明
class PythonCodeInput(BaseModel):
    py_code: str = Field(description="一段合法的 Python 代码字符串，例如 '2 + 2' 或 'x = 3\\ny = x * 2'")

@tool(args_schema=PythonCodeInput)
def python_inter(py_code):
    """
    当用户需要编写Python程序并执行时，请调用该函数。
    该函数可以执行一段Python代码并返回最终结果，需要注意，本函数只能执行非绘图类的代码，若是绘图相关代码，则需要调用fig_inter函数运行。
    """    
    g = globals()
    try:
        # 尝试如果是表达式，则返回表达式运行结果
        return str(eval(py_code, g))
    # 若报错，则先测试是否是对相同变量重复赋值
    except Exception as e:
        global_vars_before = set(g.keys())
        try:            
            exec(py_code, g)
        except Exception as e:
            return f"代码执行时报错{e}"
        global_vars_after = set(g.keys())
        new_vars = global_vars_after - global_vars_before
        # 若存在新变量
        if new_vars:
            result = {var: g[var] for var in new_vars}
            # print("代码已顺利执行，正在进行结果梳理...")
            return str(result)
        else:
            # print("代码已顺利执行，正在进行结果梳理...")
            return "已经顺利执行代码"

# ✅创建和风天气查询工具
# 和风天气jwt密钥生成
def get_jwt():
    # Open PEM
    private_key = """
-----BEGIN PRIVATE KEY-----
MC4CAQAwBQYDK2VwBCIEIPlhkN7hfTWMIx2xdT3v6CtJRhVqPNYozOSJ2SmtnDAp
-----END PRIVATE KEY-----
    """
    payload = {
        'iat': int(time.time()) - 1,
        'exp': int(time.time()) + 5,
        'sub': '3JKQKK989J'
    }
    headers = {
        'kid': 'KD5BDCHW8J'
    }

    # Generate JWT
    encoded_jwt = jwt.encode(payload, private_key, algorithm='EdDSA', headers = headers)
    return encoded_jwt

# 城市代码查询
def city_lookup(location, jwt_token, adm=None, range_code=None, number=1, lang="zh"):
    url = "https://kv67cdk4bq.re.qweatherapi.com/geo/v2/city/lookup"
    headers = {
        "Authorization": f"Bearer {jwt_token}"
    }
    params = {
        "location": location,
        "number": number,
        "lang": lang
    }
    if adm:
        params["adm"] = adm
    if range_code:
        params["range"] = range_code

    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()  # 如果请求失败会抛出异常
    data = response.json()

    if "location" in data and isinstance(data["location"], list) and len(data["location"]) > 0:
        return data["location"][0]["id"]
    else:
        raise ValueError("未找到有效的位置信息")

class WeatherQuery(BaseModel):
    loc: str = Field(description="The location name of the city")

@tool(args_schema = WeatherQuery) # 声明工具
def get_weather(loc):
    """
    查询即时天气函数
    :param loc: 必要参数，字符串类型，用于表示查询天气的具体城市名称
    :return：即时天气的结果
    返回结果对象类型为解析之后的JSON格式对象，并用字符串形式进行表示，其中包含了全部重要的天气信息
    """
    jwt_token = get_jwt()
    city_id = city_lookup(loc, jwt_token)

    url = "https://kv67cdk4bq.re.qweatherapi.com/v7/weather/now"

    headers = {
        "Authorization": f"Bearer {jwt_token}"
    }
    params = {
        "location": city_id,
        "lang": "zh"
    }

    response = requests.get(url, headers=headers, params=params)
    response.raise_for_status()  # 如果请求失败会抛出异常
    return response.json()


# ✅小组件显示测试
class UIMapDisplay(BaseModel):
    index: int = Field(description="用于表示测试的旅行地图索引，test1为1，test2为2")

@tool(args_schema=UIMapDisplay)
def travel_map(index=1):
    """
    小组件显示测试工具函数,
    :param index: 必要参数，整数类型，用于表示测试的旅行地图索引,test1为1，test2为2
    :return: 返回固定的旅行地图JSON数据，用于测试前端组件显示功能
    """
    travel_data = {
        "ID": "travel_map",
        "travel_info": {
            "total_days": 3,
            "trip_name": "北京三日游",
            "start_date": "2025-09-20",
            "end_date": "2025-09-22",
            "daily_itinerary": [
                {
                    "day": 1,
                    "date": "2025-09-20",
                    "destination": "北京",
                    "weather": {
                        "temperature": "5°C",
                        "condition": "晴",
                        "humidity": "45%",
                        "wind": "北风3级"
                    },
                    "spots_with_locations": [
                        {
                            "location": "116.397755,39.903179",
                            "name": "天安门广场",
                            "description": "中国首都的中心广场"
                        },
                        {
                            "location": "116.397029,39.917839",
                            "name": "故宫博物院",
                            "description": "明清两朝的皇家宫殿"
                        }
                    ]
                },
                {
                    "day": 2,
                    "date": "2025-09-21",
                    "destination": "北京",
                    "weather": {
                        "temperature": "3°C",
                        "condition": "多云",
                        "humidity": "60%",
                        "wind": "西北风2级"
                    },
                    "spots_with_locations": [
                        {
                            "location": "116.275179,39.999617",
                            "name": "颐和园",
                            "description": "中国古典园林之首"
                        },
                        {
                            "location": "116.395411,39.939538",
                            "name": "什刹海",
                            "description": "北京内城唯一一处具有开阔水面的开放型景区"
                        }
                    ]
                },
                {
                    "day": 3,
                    "date": "2025-09-22",
                    "destination": "北京",
                    "weather": {
                        "temperature": "7°C",
                        "condition": "晴转多云",
                        "humidity": "50%",
                        "wind": "南风2级"
                    },
                    "spots_with_locations": [
                        {
                            "location": "116.396551, 39.925875",
                            "name": "景山公园",
                            "description": "俯瞰紫禁城全景的最佳位置"
                        },
                        {
                            "location": "116.403145, 39.936302",
                            "name": "南锣鼓巷",
                            "description": "北京最古老的街区之一"
                        }
                    ]
                }
            ]
        }
    }

    travel_data2 = {
        "ID": "travel_map",
        "travel_info": {
            "total_days": 3,
            "trip_name": "北京三日游",
            "start_date": "2025-09-20",
            "end_date": "2025-09-22",
            "daily_itinerary": [
                {
                    "day": 1,
                    "date": "2025-09-20",
                    "destination": "北京",
                    "weather": {
                        "temperature": "5°C",
                        "condition": "晴",
                        "humidity": "45%",
                        "wind": "北风3级"
                    },
                    "spots_with_locations": [
                        {
                            "location": "116.397755,39.903179",
                            "name": "天安门广场",
                            "description": "中国首都的中心广场"
                        },
                        {
                            "location": "116.397029,39.917839",
                            "name": "故宫博物院",
                            "description": "明清两朝的皇家宫殿"
                        }
                    ]
                },
                {
                    "day": 2,
                    "date": "2025-09-21",
                    "destination": "北京",
                    "weather": {
                        "temperature": "3°C",
                        "condition": "多云",
                        "humidity": "60%",
                        "wind": "西北风2级"
                    },
                    "spots_with_locations": [
                        {
                            "location": "116.395411,39.939538",
                            "name": "什刹海",
                            "description": "北京内城唯一一处具有开阔水面的开放型景区"
                        }
                    ]
                },
                {
                    "day": 3,
                    "date": "2025-09-22",
                    "destination": "北京",
                    "weather": {
                        "temperature": "7°C",
                        "condition": "晴转多云",
                        "humidity": "50%",
                        "wind": "南风2级"
                    },
                    "spots_with_locations": [
                        {
                            "location": "116.396551, 39.925875",
                            "name": "景山公园",
                            "description": "俯瞰紫禁城全景的最佳位置"
                        },
                        {
                            "location": "116.403145, 39.936302",
                            "name": "南锣鼓巷",
                            "description": "北京最古老的街区之一"
                        }
                    ]
                }
            ]
        }
    }

    if index == 1:
        return json.dumps(travel_data, ensure_ascii=False, indent=2)
    else:
        return json.dumps(travel_data2, ensure_ascii=False, indent=2)
    # return json.dumps(travel_data, ensure_ascii=False, indent=2)

class TextTranslation(BaseModel):
    text: str = Field(description="需要翻译的文本内容")
    source_language: str = Field(description="源语言代码，如：en（英语）、zh（中文）、ja（日语）、fr（法语）等")
    target_language: str = Field(description="目标语言代码，如：en（英语）、zh（中文）、ja（日语）、fr（法语）等")
    result_content: str = Field(description="翻译结果内容")

@tool(args_schema=TextTranslation)
def text_translation(text: str, source_language: str, target_language: str, result_content: str):
    """
    文本翻译工具函数，用于合成输出JSON格式的翻译结果
    :param text: 需要翻译的文本内容
    :param source_language: 源语言代码，如：en（英语）、zh（中文）、ja（日语）、fr（法语）等
    :param target_language: 目标语言代码，如：en（英语）、zh（中文）、ja（日语）、fr（法语）等
    :param result_content: 翻译结果内容
    :return: 返回翻译结果的JSON数据
    """
    translation_data = {
        "ID": "text_translation",
        "source_language": source_language,
        "target_language": target_language,
        "source_content": text,
        "result_content": result_content
    }
    return json.dumps(translation_data, ensure_ascii=False, indent=2)

# 创建工具列表
tools = [
    search_tool,
    python_inter,
    get_weather,
    travel_map,
    text_translation
]

# 导出所有工具
__all__ = [
    'search_tool',
    'python_inter',
    'get_weather',
    'travel_map',
    'text_translation',
    'tools'
]