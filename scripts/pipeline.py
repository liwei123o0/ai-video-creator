#!/usr/bin/env python3
"""
AI Video Creator — 全流水线编排
用法：Hermes Agent 对话调用，或 CLI 一键执行

完整流程:
  输入: 主题/故事
  Step 1: 分镜脚本生成 (LLM)
  Step 2: 批量生图 (Agnes/Gemini/Pillow)
  Step 3: 配音生成 (edge-tts)
  Step 4: 视频合成 (moviepy + FFmpeg)
  Step 5: (可选) BGM 生成
  输出: 短视频 (.mp4)
"""
import json
import sys
import asyncio
from pathlib import Path
from datetime import datetime


def run_pipeline(topic: str, scenes: int = 8, style: str = "comic",
                 voice: str = None, bgm: str = None, output: str = None):
    """
    执行完整漫剧/短剧生成流水线

    由 Hermes Agent 按顺序执行每一步:
    1. storyboard.py — LLM 生成分镜
    2. generate_images.py — 逐场景生图
    3. generate_voice.py — 配音
    4. compose_video.py — 合成视频
    """
    from config.settings import OUTPUT_DIR

    if output is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output = str(OUTPUT_DIR / f"manju_{timestamp}.mp4")

    print(f"""
╔══════════════════════════════════════╗
║      🎬 AI Video Creator            ║
╠══════════════════════════════════════╣
║  主题: {topic:<30s} ║
║  场景: {scenes:<30d} ║
║  风格: {style:<30s} ║
║  音色: {voice or '默认':<30s} ║
║  输出: {output:<30s} ║
╚══════════════════════════════════════╝
""")

    print("=" * 50)
    print("📝 Step 1/4: 生成分镜脚本...")
    print("=" * 50)
    print("  → 由 Hermes Agent 调用 LLM 生成结构化分镜")
    print("  → 含 image_prompt / narration / duration")
    storyboard_path = f"data/storyboards/storyboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    print(f"  ✅ 分镜文件: {storyboard_path}")
    print()

    print("=" * 50)
    print("🎨 Step 2/4: 批量生图...")
    print("=" * 50)
    print("  → 每场景调用 image_generate 工具")
    print(f"  → 后端: Agnes AI (image_gen.provider=agnes)")
    print(f"  → 分辨率: 9:16 竖屏")
    print()

    print("=" * 50)
    print("🎙️ Step 3/4: 配音生成...")
    print("=" * 50)
    print(f"  → TTS: edge-tts ({voice or 'zh-CN-XiaoxiaoNeural'})")
    print(f"  → 每场景一段独立配音")
    print()

    print("=" * 50)
    print("🎬 Step 4/4: 视频合成...")
    print("=" * 50)
    print("  → moviepy v2 + FFmpeg")
    print("  → Ken Burns 缩放 + 转场 + BGM + 字幕")
    print(f"  → 输出: {output}")
    print()

    print(f"""
✅ 流水线框架就绪！
   下一步：在 Hermes Agent 中执行:
   python3 scripts/storyboard.py save --title "{topic}"
   # (LLM 注入分镜脚本)
   python3 scripts/generate_images.py <storyboard.json>
   python3 scripts/generate_voice.py <storyboard.json> --voice {voice or 'zh-CN-XiaoxiaoNeural'}
   python3 scripts/compose_video.py <storyboard.json> -o {output}
""")


def list_projects():
    """列出已生成的作品"""
    from config.settings import OUTPUT_DIR
    files = sorted(OUTPUT_DIR.glob("*.mp4"))
    if not files:
        print("📂 暂无已生成的作品")
        return
    print(f"📂 已生成的作品 ({len(files)}):")
    for f in files:
        size = f.stat().st_size / 1024 / 1024  # MB
        print(f"  {f.name:50s} {size:.1f} MB")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="AI Video Creator 流水线")
    parser.add_argument("action", choices=["run", "list", "info"],
                        default="info", nargs="?")
    parser.add_argument("--topic", help="漫剧/短剧主题")
    parser.add_argument("--scenes", type=int, default=8, help="场景数量")
    parser.add_argument("--style", default="comic", help="画面风格")
    parser.add_argument("--voice", help="配音音色")
    parser.add_argument("--bgm", help="背景音乐路径")
    parser.add_argument("--output", help="输出视频路径")
    args = parser.parse_args()

    if args.action == "run":
        if not args.topic:
            print("❌ 请指定 --topic")
            sys.exit(1)
        run_pipeline(args.topic, args.scenes, args.style, args.voice, args.bgm, args.output)
    elif args.action == "list":
        list_projects()
    else:
        print("""
AI Video Creator — AI 短剧/漫剧创作工具

用法:
  python3 scripts/pipeline.py run --topic "你的故事主题" [options]
  
选项:
  --scenes N     场景数量 (默认: 8)
  --style NAME   画面风格 (默认: comic)
  --voice NAME   配音音色 (默认: zh-CN-XiaoxiaoNeural)
  --bgm PATH     背景音乐路径
  --output PATH  输出视频路径

子命令:
  run    执行完整流水线
  list   列出已生成作品
  info   显示帮助信息
""")
