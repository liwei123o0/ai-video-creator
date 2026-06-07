#!/usr/bin/env python3
"""
第1集合成脚本 — 逆向高考
图片+配音+BGM → 第1集成片 .mp4
"""
from moviepy import *
from pathlib import Path

ASSETS = Path("/home/lw/ai-video-creator/assets")
OUTPUT = Path("/home/lw/ai-video-creator/output")
OUTPUT.mkdir(parents=True, exist_ok=True)

# ── 镜头配置（图片路径, 配音路径, 显示时长秒） ──
shots = [
    {
        "img": str(ASSETS / "images/ep01/01-1-礼堂全景.png"),
        "audio": None,
        "duration": 5.0,
        "name": "礼堂全景",
    },
    {
        "img": str(ASSETS / "images/ep01/01-2-校长宣布.png"),
        "audio": str(ASSETS / "audio/ep01/01-1-校长开场.mp3"),
        "duration": 6.0,
        "name": "校长开场",
    },
    {
        "img": str(ASSETS / "images/ep01/01-2-校长宣布.png"),
        "audio": str(ASSETS / "audio/ep01/01-2-校长宣布.mp3"),
        "duration": 5.0,
        "name": "校长宣布改革",
    },
    {
        "img": str(ASSETS / "images/ep01/01-3-全场震惊.png"),
        "audio": None,
        "duration": 4.0,
        "name": "全场震惊",
    },
    {
        "img": str(ASSETS / "images/ep01/01-4-林一反应.png"),
        "audio": str(ASSETS / "audio/ep01/01-4-校长禁令.mp3"),
        "duration": 6.0,
        "name": "林一惊醒",
    },
    {
        "img": str(ASSETS / "images/ep01/01-5-学生炸锅.png"),
        "audio": str(ASSETS / "audio/ep01/01-5-学生A.mp3"),
        "duration": 5.0,
        "name": "学生炸锅",
    },
    {
        "img": str(ASSETS / "images/ep01/01-6-AI回忆.png"),
        "audio": str(ASSETS / "audio/ep01/01-6-林一独白.mp3"),
        "duration": 6.0,
        "name": "AI回忆",
    },
    {
        "img": str(ASSETS / "images/ep01/01-7-张老师.png"),
        "audio": str(ASSETS / "audio/ep01/01-7-张老师.mp3"),
        "duration": 5.0,
        "name": "张老师",
    },
    {
        "img": str(ASSETS / "images/ep01/01-8-黑屏字幕.png"),
        "audio": None,
        "duration": 5.0,
        "name": "黑屏字幕",
    },
]

def make_clip(shot):
    """创建单镜剪辑：图片 + Ken Burns 缓慢缩放 + 配音"""
    img_clip = ImageClip(shot["img"], duration=shot["duration"])
    
    # Ken Burns 效果：缓慢放大至 1.08x
    img_clip = img_clip.resized(
        lambda t: 1 + 0.08 * (t / shot["duration"])
    ).with_position(("center", "center"))
    
    # 如果有配音，叠加音频
    if shot["audio"] and Path(shot["audio"]).exists():
        audio_clip = AudioFileClip(shot["audio"])
        img_clip = img_clip.with_audio(audio_clip)
    
    return img_clip

print("🎬 正在合成第1集...")

# 生成所有镜头剪辑
clips = [make_clip(s) for s in shots]

# 拼接所有镜头
final = concatenate_videoclips(clips, method="compose")

# 加载 BGM（降低音量）
bgm = AudioFileClip(str(ASSETS / "bgm/suspenseful_bgm.mp3")).with_effects([
    afx.MultiplyVolume(0.15),  # 15% 音量，不盖过人声
])

# 让 BGM 循环到与视频等长
bgm_looped = bgm.loop(duration=final.duration)

# 混合音频（配音 + BGM）
if final.audio:
    final_audio = CompositeAudioClip([bgm_looped, final.audio])
else:
    final_audio = bgm_looped

final = final.with_audio(final_audio)

# 输出
output_path = str(OUTPUT / "逆向高考_第1集_新规.mp4")
final.write_videofile(
    output_path,
    fps=24,
    codec="libx264",
    audio_codec="aac",
    threads=2,
)

print(f"\n✅ 第1集成片: {output_path}")
print(f"   时长: {final.duration:.1f}s")
