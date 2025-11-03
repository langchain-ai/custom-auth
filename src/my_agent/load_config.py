from typing import List, Any, Dict
import json
from dotenv import load_dotenv
import os

class Configration:
    """读取 .env 与 servers_config.json"""
    
    def __init__(self) -> None:
        load_dotenv()
        self.api_key: str = os.getenv("LLM_API_KEY") or ""
        self.base_url: str | None = os.getenv("BASE_URL")  # DeepSeek 用 https://api.deepseek.com
        self.model: str = os.getenv("MODEL") or "deepseek-chat"
        
        if not self.api_key:
            raise ValueError('❌ 未找到 LLM_API_KEY, 请在 .env 中配置')
    
    @staticmethod
    def load_servers(file_path: str = "servers_config.json") -> Dict[str, Any]:
        # 获取当前文件所在目录的绝对路径
        current_dir = os.path.dirname(os.path.abspath(__file__))
        # 拼接成 servers_config.json 的绝对路径
        abs_file_path = os.path.join(current_dir, file_path)
        with open(abs_file_path, "r", encoding="utf-8") as f:
            return json.load(f).get("mcpServers", {})