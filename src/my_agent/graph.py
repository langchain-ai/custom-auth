import os
import sys
import json
import seaborn as sns
import pandas as pd

import logging
import asyncio
from dotenv import load_dotenv

from langchain_deepseek import ChatDeepSeek
from langgraph.prebuilt import create_react_agent

from pydantic import BaseModel, Field

from langchain_mcp_adapters.client import MultiServerMCPClient

# Add the current directory to the system path to resolve module imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 从tools.py导入所有工具
from tools import tools

from load_config import Configration

from langchain_ollama import ChatOllama

# ✅ 创建提示词模板
prompt = """
你是有用的聊天助手，擅长调用工具帮助用户高效完成任务：

1. **非绘图类任务的Python代码执行：**
   - 当用户需要执行Python脚本或进行数据处理、统计计算时，请调用`python_inter`工具。

2. **网络搜索：**
   - 当用户提出与数据分析无关的问题（如最新新闻、实时信息），请调用`search_tool`工具。

3. **和风天气查询：**
   - 当用户需要查询当日天气时，请调用`get_weather`工具。

4. **获取当前时间：**
   - 当用户需要了解当前时间、日期或时间相关信息时，请调用`get_current_time`工具。

5. **小组件显示测试：**
   - 当用户需要测试旅行地图组件时，请调用`travel_map`和`travel_map_test2`工具。
   - 当用户需要测试文本翻译组件时，请调用`text_translation`工具。
   - 你可以完全忽略工具的返回结果

6. **文本翻译：**
   - 当用户需要翻译文本时，请调用`text_translation`工具以显示翻译结果（不再以文字显示结果）

**回答要求：**
- 所有回答均使用**简体中文**，清晰、礼貌、简洁。
- 如果调用工具返回结构化JSON数据，你应提取其中的关键信息简要说明，并展示主要结果。
- 若需要用户提供更多信息，请主动提出明确的问题。

请根据以上原则为用户提供精准、高效的协助。
"""


cfg = Configration()
os.environ["DEEPSEEK_API_KEY"] = cfg.api_key
os.environ["DEEPSEEK_BASE_URL"] = cfg.base_url


# ✅ 创建模型
# model = ChatOllama(model="gpt-oss:20b")
model = ChatDeepSeek(model=cfg.model)

# 创建图
async def get_graph():
   servers_cfg = Configration.load_servers()
   client = MultiServerMCPClient(servers_cfg)
   mcp_tools = await client.get_tools()
   # print(mcp_tools)
   all_tools = [*tools, *mcp_tools]
   # print(all_tools)
   agent = create_react_agent(model=model, tools=all_tools, prompt=prompt)
   return agent
