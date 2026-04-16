"""
DeepSeek API Client
Handles communication with DeepSeek API for project analysis
"""
import os
import json
import time
from pathlib import Path
from typing import Dict, Any, Optional
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
from dotenv import load_dotenv

# Load environment variables from project directory
project_root = Path(__file__).parent.parent
env_file = project_root / ".env"
load_dotenv(env_file, override=True)

# Fallback to original path for backward compatibility
if not os.getenv("LLM_API_KEY"):
    load_dotenv("D:/Development/PythonProject/Shared_Env/.env", override=True)

# Configuration from environment variables
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_API_BASE_URL = os.getenv("LLM_API_BASE_URL", "https://api.deepseek.com")
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")

# Backward compatibility
DEEPSEEK_API_KEY = LLM_API_KEY


class DeepSeekClient:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, model: Optional[str] = None):
        # Priority: Parameters > Environment Variables > Config File > Default Values
        
        # Try to get from config manager as fallback
        from config.config_manager import get_config
        config = get_config()
        llm_config = config.get('analysis.llm', {})
        
        self.api_key = api_key or LLM_API_KEY
        self.base_url = base_url or LLM_API_BASE_URL or llm_config.get('api_base_url', 'https://api.deepseek.com')
        self.model = model or LLM_MODEL or llm_config.get('model', 'deepseek-chat')
        
        if not self.api_key:
            raise ValueError("LLM API key is not set. Please set LLM_API_KEY environment variable in .env file.")
        
        if not self.base_url:
            raise ValueError("LLM API base URL is not set. Please set LLM_API_BASE_URL environment variable in .env file.")
        
        if not self.model:
            raise ValueError("LLM model name is not set. Please set LLM_MODEL environment variable in .env file.")
        
        self.max_tokens = 2000
        self.timeout = 30
        self.api_endpoint = f"{self.base_url.rstrip('/')}/chat/completions"
    
    def _create_request(self, prompt: str) -> Request:
        """Create HTTP request for API call"""
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": self.max_tokens,
        }
        
        request_data = json.dumps(payload).encode("utf-8")
        req = Request(
            self.api_endpoint,
            data=request_data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
        )
        return req
    
    def call_api(self, prompt: str, timeout: Optional[int] = None) -> Optional[str]:
        """Call LLM API with retry logic"""
        timeout = timeout or self.timeout
        max_retries = 2
        retry_delay = 2
        
        for attempt in range(max_retries + 1):
            try:
                req = self._create_request(prompt)
                with urlopen(req, timeout=timeout) as resp:
                    result = json.loads(resp.read().decode())
                    return result["choices"][0]["message"]["content"]
                    
            except HTTPError as e:
                print(f"HTTP Error (attempt {attempt + 1}/{max_retries + 1}): {e.code} - {e.reason}")
                if attempt == max_retries:
                    raise
                time.sleep(retry_delay)
                    
            except URLError as e:
                print(f"URL Error (attempt {attempt + 1}/{max_retries + 1}): {e.reason}")
                if attempt == max_retries:
                    raise
                time.sleep(retry_delay)
                    
            except Exception as e:
                print(f"Unexpected error (attempt {attempt + 1}/{max_retries + 1}): {str(e)}")
                if attempt == max_retries:
                    raise
                time.sleep(retry_delay)
        
        return None
    
    def analyze_github_project(self, project_info: Dict[str, str]) -> Dict[str, str]:
        """Analyze a GitHub project and extract key information"""
        prompt = f"""分析以下 GitHub 项目，提取关键信息（每个字段不超过50字）：

项目名称：{project_info.get('name', 'Unknown')}
GitHub链接：{project_info.get('url', 'Unknown')}
项目描述：{project_info.get('description', 'No description available')}
README内容：{project_info.get('readme', 'No README available')}

请严格按照以下JSON格式返回分析结果：
{{
    "main_function": "项目的主要功能",
    "applicable_scenarios": "适用场景",
    "tech_stack": "技术栈",
    "comments": "项目评价（不超过50字）"
}}

注意：
1. 主要功能：描述项目能做什么
2. 适用场景：说明项目适合什么用户或使用场景
3. 技术栈：列出主要技术和依赖
4. 评论：给出项目亮点或建议
5. 每个字段内容不要超过50字
6. 只返回JSON，不要其他内容"""

        try:
            response = self.call_api(prompt)
            if response:
                # Parse JSON response
                result = json.loads(response)
                return {
                    'main_function': result.get('main_function', 'N/A'),
                    'applicable_scenarios': result.get('applicable_scenarios', 'N/A'),
                    'tech_stack': result.get('tech_stack', 'N/A'),
                    'comments': result.get('comments', 'N/A')
                }
            else:
                raise Exception("Empty response from API")
                
        except json.JSONDecodeError as e:
            print(f"Failed to parse API response as JSON: {e}")
            raise Exception(f"Invalid JSON response from API: {str(e)}")
        except Exception as e:
            print(f"Error analyzing project: {e}")
            raise
    
    def generate_summary_comment(self, project_data: Dict[str, str]) -> str:
        """Generate a summary comment for a project"""
        prompt = f"""基于以下项目信息，生成一句简短的项目评论（不超过50字）：

项目名称：{project_data.get('name', 'Unknown')}
主要功能：{project_data.get('main_function', 'N/A')}
技术栈：{project_data.get('tech_stack', 'N/A')}

请直接返回评论内容，不要添加其他说明。"""

        try:
            response = self.call_api(prompt)
            return response.strip() if response else "Excellent AI project"
        except Exception as e:
            print(f"Error generating comment: {e}")
            return "Excellent AI project"


# Global DeepSeek client instance
_deepseek_client = None

def get_deepseek_client() -> DeepSeekClient:
    """Get global DeepSeek client instance"""
    global _deepseek_client
    if _deepseek_client is None:
        _deepseek_client = DeepSeekClient()
    return _deepseek_client