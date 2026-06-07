"""AI Video Creator 配置管理"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 项目根目录
PROJECT_DIR = Path(__file__).resolve().parent.parent

# 加载 .env
load_dotenv(PROJECT_DIR / ".env")

# Agnes AI
AGNES_IMAGE_KEY = os.getenv("AGNES_IMAGE_KEY", "")

# 路径
DATA_DIR = PROJECT_DIR / "data"
STORYBOARD_DIR = DATA_DIR / "storyboards"
IMAGE_DIR = DATA_DIR / "images"
AUDIO_DIR = DATA_DIR / "audio"
BGM_DIR = DATA_DIR / "bgm"
OUTPUT_DIR = DATA_DIR / "output"

# 默认参数
DEFAULT_VOICE = os.getenv("DEFAULT_VOICE", "zh-CN-XiaoxiaoNeural")
OUTPUT_FPS = int(os.getenv("OUTPUT_FPS", "24"))
OUTPUT_WIDTH = int(os.getenv("OUTPUT_WIDTH", "1088"))
OUTPUT_HEIGHT = int(os.getenv("OUTPUT_HEIGHT", "1920"))

# 确保目录存在
for d in [STORYBOARD_DIR, IMAGE_DIR, AUDIO_DIR, BGM_DIR, OUTPUT_DIR]:
    d.mkdir(parents=True, exist_ok=True)
