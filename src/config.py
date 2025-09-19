import os
from pydantic import BaseModel
from dotenv import load_dotenv

# 优先加载 .env
load_dotenv()


class Settings(BaseModel):
    """全局配置，优先读取环境变量；未设置时回退到用户提供的示例密钥。"""

    # Moonshot(Kimi) 模型
    moonshot_base_url: str = os.getenv("MOONSHOT_BASE_URL", "https://api.moonshot.cn/v1")
    moonshot_model: str = os.getenv("MOONSHOT_MODEL", "kimi-k2-0905-preview")
    moonshot_api_key: str = os.getenv(
        "MOONSHOT_API_KEY",
        "sk-0XyXKhUPDiGuw9vYYPWxjXs34O1wym8wq5cXjxAb0AVnSbpH",
    )

    # Bocha 搜索 API
    bocha_base_url: str = os.getenv("BOCHA_BASE_URL", "https://api.bochaai.com/v1/ai-search")
    bocha_api_key: str = os.getenv(
        "BOCHA_API_KEY",
        "sk-64ea6529581e41dfa2ae4d638244f949",
    )

    # 问答 API（swl.qutke.com）
    qa_base_url: str = os.getenv(
        "QA_BASE_URL", "https://swl.qutke.com/api/v1/chat/completions"
    )
    qa_api_key: str = os.getenv(
        "QA_API_KEY",
        "towa-k5ZGwNTKj0THt7s5yKTBJjkT0cDWeFUw6HXsLoPY7k6BBUHV6kF7Vaud471dy",
    )


settings = Settings()  # 单例
