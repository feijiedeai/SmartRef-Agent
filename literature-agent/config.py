import os
from dotenv import load_dotenv

load_dotenv()

# AI配置
API_KEY = os.getenv("API_KEY")
BASE_URL = os.getenv("BASE_URL", "https://open.bigmodel.cn/api/paas/v4")
MODEL = os.getenv("MODEL", "glm-4")

# Crossref配置
CROSSREF_API = os.getenv("CROSSREF_API", "https://api.crossref.org")
