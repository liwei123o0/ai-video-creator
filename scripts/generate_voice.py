#!/usr/bin/env python3
"""
配音生成器 — 每场景台词转语音
后端：edge-tts（首选，免费）/ CosyVoice（进阶）
"""
import asyncio
import json
import sys
from pathlib import Path


async def generate_voices(storyboard_path: str, voice: str = None, output_dir: str = None):
    """
    遍历分镜脚本，每场景生成配音

    参数:
        storyboard_path: 分镜 JSON 文件路径
        voice: edge-tts 音色
        output_dir: 音频输出目录
    """
    from config.settings import AUDIO_DIR, DEFAULT_VOICE
    import edge_tts

    if voice is None:
        voice = DEFAULT_VOICE
    if output_dir is None:
        output_dir = str(AUDIO_DIR)

    Path(output_dir).mkdir(parents=True, exist_ok=True)

    with open(storyboard_path, encoding="utf-8") as f:
        storyboard = json.load(f)

    scenes = storyboard.get("scenes", storyboard)
    if isinstance(scenes, dict):
        scenes = [scenes]

    for scene in scenes:
        narration = scene["narration"]
        scene_num = scene["scene"]
        audio_path = str(Path(output_dir) / f"scene_{scene_num:02d}.mp3")

        print(f"🎙️ Scene {scene_num:02d}: 生成配音 ({len(narration)}字)...")

        communicate = edge_tts.Communicate(narration, voice)
        await communicate.save(audio_path)

        scene["audio_path"] = audio_path
        scene["duration"] = max(12, len(narration) // 12)  # ~12字/秒

        print(f"   ✅ {audio_path}")

    # 回写音频路径及时长
    with open(storyboard_path, "w", encoding="utf-8") as f:
        json.dump(storyboard, f, ensure_ascii=False, indent=2)

    total_dur = sum(s.get("duration", 15) for s in scenes)
    print(f"\n✅ 配音完成！共 {len(scenes)} 段，总时长 ~{total_dur}秒")
    return total_dur


def list_voices():
    """列出可用的中文 edge-tts 音色"""
    voices = [
        ("zh-CN-XiaoxiaoNeural", "女声，亲切自然（推荐）"),
        ("zh-CN-YunxiNeural", "男声，沉稳"),
        ("zh-CN-YunyeNeural", "男声，年轻"),
        ("zh-CN-XiaoyiNeural", "女声，活泼"),
        ("zh-CN-YunyangNeural", "男声，新闻播报"),
    ]
    print("📢 可用中文音色:")
    for v, desc in voices:
        print(f"  {v:30s} — {desc}")
    return voices


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="配音生成工具")
    parser.add_argument("storyboard", help="分镜 JSON 文件路径")
    parser.add_argument("--voice", default="zh-CN-XiaoxiaoNeural", help="edge-tts 音色")
    parser.add_argument("--list-voices", action="store_true", help="列出可用音色")
    args = parser.parse_args()

    if args.list_voices:
        list_voices()
    else:
        asyncio.run(generate_voices(args.storyboard, args.voice))
