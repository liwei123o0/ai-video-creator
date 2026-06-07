#!/usr/bin/env python3
"""
分镜脚本生成器 — LLM 将主题转为结构化分镜脚本
输出 JSON 格式：scenes[{image_prompt, narration, duration}]
"""
import json
import sys
from pathlib import Path
from datetime import datetime

# 这个脚本由 Hermes Agent 调用，LLM 直接注入 storyboard 内容
# 用法: 在 Hermes 中读取模板，LLM 填充后写入文件

STORYBOARD_TEMPLATE = {
    "title": "",
    "style": "comic",
    "total_duration": 0,
    "scenes": [
        {
            "scene": 1,
            "image_prompt": "画面描述 — 漫画风格，包含角色、场景、氛围",
            "narration": "配音台词",
            "duration": 15
        }
    ]
}


def save_storyboard(storyboard: list, title: str, output_dir: str = None):
    """保存分镜脚本为 JSON"""
    if output_dir is None:
        output_dir = str(Path(__file__).resolve().parent.parent / "data" / "storyboards")

    Path(output_dir).mkdir(parents=True, exist_ok=True)

    total_dur = sum(s.get("duration", 15) for s in storyboard)
    filename = f"storyboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

    data = {
        "title": title,
        "style": "comic",
        "total_duration": total_dur,
        "scenes": storyboard,
        "created_at": datetime.now().isoformat()
    }

    path = Path(output_dir) / filename
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"✅ 分镜脚本已保存: {path}")
    print(f"📊 {len(storyboard)} 场景，总时长 ~{total_dur}秒")
    return str(path)


def load_storyboard(path: str) -> dict:
    """加载分镜脚本 JSON"""
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def print_storyboard(storyboard: dict):
    """打印分镜脚本概览"""
    print(f"\n🎬 {storyboard['title']}")
    print(f"  风格: {storyboard['style']}")
    print(f"  总时长: ~{storyboard['total_duration']}秒 ({storyboard['total_duration']//60}分{storyboard['total_duration']%60}秒)")
    print(f"  场景数: {len(storyboard['scenes'])}\n")
    for s in storyboard['scenes']:
        print(f"  Scene {s['scene']:02d} [{s['duration']}s]")
        print(f"    🎨 {s['image_prompt'][:80]}...")
        print(f"    🎙️ {s['narration'][:60]}...")
        print()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="分镜脚本工具")
    parser.add_argument("action", choices=["show", "save"])
    parser.add_argument("--path", help="JSON 文件路径")
    parser.add_argument("--title", default="未命名漫剧", help="作品标题")
    args = parser.parse_args()

    if args.action == "show" and args.path:
        sb = load_storyboard(args.path)
        print_storyboard(sb)
    elif args.action == "save":
        # 从 stdin 读取 storyboard JSON
        data = json.load(sys.stdin)
        save_storyboard(data.get("scenes", data), args.title)
