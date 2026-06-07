#!/usr/bin/env python3
"""
视频合成器 — 图片+配音→最终视频
后端：moviepy v2 + FFmpeg
效果：Ken Burns 缓慢缩放 + 转场 + BGM + 字幕
"""
import json
import subprocess
import sys
from pathlib import Path


def compose_video(storyboard_path: str, output_path: str = None,
                  bgm_path: str = None, fps: int = 24):
    """
    合成最终视频

    参数:
        storyboard_path: 分镜 JSON（含 image_path + audio_path + duration）
        output_path: 输出视频路径
        bgm_path: 背景音乐路径（可选）
        fps: 帧率
    """
    from config.settings import OUTPUT_DIR, BGM_DIR, OUTPUT_FPS

    if output_path is None:
        output_path = str(OUTPUT_DIR / "manju_video.mp4")
    if fps is None:
        fps = OUTPUT_FPS

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)

    with open(storyboard_path, encoding="utf-8") as f:
        storyboard = json.load(f)

    scenes = storyboard.get("scenes", storyboard)
    if isinstance(scenes, dict):
        scenes = [scenes]

    # ===== 使用 moviepy v2 API =====
    from moviepy import ImageClip, AudioFileClip, concatenate_videoclips, CompositeAudioClip

    clips = []
    for scene in scenes:
        img_path = scene.get("image_path")
        audio_path = scene.get("audio_path")
        duration = scene.get("duration", 15)

        if not img_path or not Path(img_path).exists():
            print(f"⚠️ Scene {scene['scene']:02d}: 图片不存在，跳过")
            continue

        img = ImageClip(img_path, duration=duration)

        # Ken Burns 缓慢缩放效果
        dur = duration
        img = img.resized(lambda t, d=dur: 1 + 0.015 * t).with_position(
            lambda t, d=dur: (-8 * t / d, -8 * t / d)
        )

        if audio_path and Path(audio_path).exists():
            audio = AudioFileClip(audio_path)
            img = img.with_audio(audio)

        clips.append(img)

    if not clips:
        print("❌ 没有可用素材，无法合成视频")
        return None

    # 拼接（带交叉淡入淡出）
    final = concatenate_videoclips(clips, method="compose", padding=-0.3)

    # BGM
    if bgm_path and Path(bgm_path).exists():
        print(f"🎵 添加 BGM: {bgm_path}")
        bgm = AudioFileClip(bgm_path).with_volume_scaled(0.12).with_duration(final.duration)
        final_audio = CompositeAudioClip([final.audio, bgm])
        final = final.with_audio(final_audio)

    # 输出
    print(f"\n🎬 正在渲染视频... ({fps}fps, {final.duration:.0f}秒)")
    final.write_videofile(
        output_path,
        fps=fps,
        codec="libx264",
        audio_codec="aac",
        preset="medium",
        threads=2
    )

    print(f"\n✅ 视频已生成: {output_path}")
    print(f"📊 {len(clips)} 场景, {final.duration:.0f}秒, {fps}fps")
    return output_path


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="视频合成工具")
    parser.add_argument("storyboard", help="分镜 JSON 文件路径")
    parser.add_argument("--output", "-o", help="输出视频路径")
    parser.add_argument("--bgm", help="背景音乐路径")
    parser.add_argument("--fps", type=int, default=24, help="帧率")
    args = parser.parse_args()

    compose_video(args.storyboard, args.output, args.bgm, args.fps)
