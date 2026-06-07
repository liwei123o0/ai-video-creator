#!/usr/bin/env python3
"""
第1集合成脚本 v2 — 用 ffmpeg 直接合成（不依赖 moviepy）
图片+配音+BGM → 第1集成片 .mp4
"""
import subprocess, json, math, os, tempfile
from pathlib import Path

ASSETS = Path("/home/lw/ai-video-creator/assets")
OUTPUT = Path("/home/lw/ai-video-creator/output")
OUTPUT.mkdir(parents=True, exist_ok=True)
TMP = Path(tempfile.mkdtemp(prefix="compose_ep01_"))

# ── 镜头配置 ──
# (图片, 配音, 时长秒, 起始缩放, 结束缩放)
shots = [
    ("images/ep01/01-1-礼堂全景.png",    None,                      5.0, 1.0, 1.06),
    ("images/ep01/01-2-校长宣布.png",    "audio/ep01/01-1-校长开场.mp3",  5.5, 1.0, 1.05),
    ("images/ep01/01-2-校长宣布.png",    "audio/ep01/01-2-校长宣布.mp3",  5.0, 1.0, 1.05),
    ("images/ep01/01-3-全场震惊.png",    None,                      4.0, 1.0, 1.08),
    ("images/ep01/01-4-林一反应.png",    "audio/ep01/01-4-校长禁令.mp3",  5.5, 1.0, 1.06),
    ("images/ep01/01-5-学生炸锅.png",    "audio/ep01/01-5-学生A.mp3",    4.5, 1.0, 1.07),
    ("images/ep01/01-6-AI回忆.png",      "audio/ep01/01-6-林一独白.mp3",  5.5, 1.0, 1.04),
    ("images/ep01/01-7-张老师.png",      "audio/ep01/01-7-张老师.mp3",    4.5, 1.0, 1.06),
    ("images/ep01/01-8-黑屏字幕.png",    None,                      5.0, 1.0, 1.0),
]

W, H = 768, 1024  # 竖屏 9:16
FPS = 24

def build_zoompan(img_path, out_path, duration, zoom_start, zoom_end):
    """用 ffmpeg zoompan 生成带 Ken Burns 效果的单镜视频"""
    # 计算缩放参数: zoompan 的 z 值
    # z=zoom_start + (zoom_end-zoom_start)*t/duration
    rate = (zoom_end - zoom_start) / (duration * FPS) if duration > 0 else 0
    
    # 输入尺寸
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1",
        "-i", img_path,
        "-vf",
        f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1,zoompan=z='if(eq(on,1),{zoom_start},{zoom_start}+{rate}*(on-1))':d={int(duration*FPS)}:s={W}x{H}:fps={FPS}",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-preset", "fast",
        "-t", str(duration),
        out_path
    ]
    subprocess.run(cmd, check=True, capture_output=True)

def get_audio_duration(audio_path):
    """获取音频文件时长"""
    if not audio_path or not Path(audio_path).exists():
        return 0
    cmd = [
        "ffprobe", "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        audio_path
    ]
    r = subprocess.run(cmd, check=True, capture_output=True)
    info = json.loads(r.stdout)
    return float(info["format"]["duration"])

print("🎬 正在合成第1集（ffmpeg 引擎）...")

clip_files = []

for i, (img_rel, audio_rel, dur, z_start, z_end) in enumerate(shots):
    img_abs = str(ASSETS / img_rel)
    clip_path = str(TMP / f"clip_{i:02d}.mp4")
    
    # 如果有配音，以配音长度为准
    if audio_rel:
        audio_abs = str(ASSETS / audio_rel)
        audio_dur = get_audio_duration(audio_abs)
        effective_dur = max(dur, audio_dur + 0.5)  # 配音后留0.5秒余白
    else:
        effective_dur = dur
    
    print(f"  镜{i+1:02d}: {Path(img_rel).stem} — {effective_dur:.1f}s")
    build_zoompan(img_abs, clip_path, effective_dur, z_start, z_end)
    
    # 如果有配音，叠加音频
    if audio_rel:
        audio_abs = str(ASSETS / audio_rel)
        tmp_with_audio = str(TMP / f"clip_{i:02d}_audio.mp4")
        cmd = [
            "ffmpeg", "-y",
            "-i", clip_path,
            "-i", audio_abs,
            "-c:v", "copy",
            "-c:a", "aac",
            "-shortest",
            tmp_with_audio
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        clip_path = tmp_with_audio
    else:
        # 无配音镜头也加静音音轨，保证 concat 时音轨一致
        tmp_with_audio = str(TMP / f"clip_{i:02d}_audio.mp4")
        cmd = [
            "ffmpeg", "-y",
            "-i", clip_path,
            "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
            "-c:v", "copy",
            "-c:a", "aac",
            "-shortest",
            tmp_with_audio
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        clip_path = tmp_with_audio
    
    clip_files.append(clip_path)

# ── 生成音频拼接文件列表 ──
# 先单独合成视频（无音频）
concat_list = TMP / "concat_list.txt"
with open(concat_list, "w") as f:
    for clip in clip_files:
        f.write(f"file '{clip}'\n")

video_only = str(TMP / "video_only.mp4")
subprocess.run([
    "ffmpeg", "-y", "-f", "concat", "-safe", "0",
    "-i", str(concat_list),
    "-c:v", "libx264",
    "-pix_fmt", "yuv420p",
    "-preset", "fast",
    video_only
], check=True, capture_output=True)

# ── 获取视频总时长 ──
probe = subprocess.run([
    "ffprobe", "-v", "quiet", "-print_format", "json",
    "-show_format", video_only
], check=True, capture_output=True)
total_dur = float(json.loads(probe.stdout)["format"]["duration"])
print(f"\n📏 视频总时长: {total_dur:.1f}s")

# ── 混音：BGM（低音量）+ 配音（已在各 clip 中） ──
# 由于配音已经在每个 clip 中，我们只需要添加 BGM
bgm_path = str(ASSETS / "bgm/suspenseful_bgm.mp3")

# 用 amix 混合 BGM 到主音频，BGM 设为 0.15 音量
output_path = str(OUTPUT / "逆向高考_第1集_新规.mp4")
subprocess.run([
    "ffmpeg", "-y",
    "-i", video_only,
    "-i", bgm_path,
    "-filter_complex",
    f"[1:a]volume=0.15[a1];[0:a][a1]amix=inputs=2:duration=first[outa]",
    "-c:v", "copy",
    "-map", "0:v:0",
    "-map", "[outa]",
    "-c:a", "aac",
    "-b:a", "128k",
    "-shortest",
    output_path
], check=True, capture_output=True)

# ── 清理临时文件 ──
subprocess.run(["rm", "-rf", TMP], capture_output=True)

# ── 结果 ──
file_size = os.path.getsize(output_path) / (1024*1024)
print(f"\n✅ 第1集成片完成!")
print(f"   路径: {output_path}")
print(f"   时长: {total_dur:.1f}s")
print(f"   大小: {file_size:.1f} MB")
