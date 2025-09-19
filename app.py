import os
import sys

# 确保项目根目录与 src 可被导入
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# 直接导入前端脚本；其内部会注册并渲染 Streamlit 页面
from src.frontend import app as _  # noqa: F401



