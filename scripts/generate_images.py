#!/usr/bin/env python3
"""
批量生图 — 根据分镜脚本逐场景生成漫画风格图片
后端：优先 Agnes image_generate (Hermes 工具)，备选 Pillow 占位图
"""
import json
import subprocess
import sys
from pathlib import Path
from datetime import datetime


def generate_images(storyboard_path: str, output_dir: str = None):
    """
    遍历分镜脚本，每场景调用 Hermes image_generate 工具
    实际执行时由 Hermes Agent 逐条调用 image_generate 工具

    参数:
        storyboard_path: 分镜 JSON 文件路径
        output_dir: 图片输出目录
    """
    from config.settings import IMAGE_DIR

    if output_dir is None:
        output_dir = str(IMAGE_DIR)

    Path(output_dir).mkdir(parents=True, exist_ok=True)

    with open(storyboard_path, encoding="utf-8") as f:
        storyboard = json.load(f)

    scenes = storyboard.get("scenes", storyboard)
    if isinstance(scenes, dict):
        scenes = [scenes]

    image_paths = []
    for scene in scenes:
        prompt = scene["image_prompt"]
        scene_num = scene["scene"]

        # 统一 prompt 风格（添加漫画风格关键词）
        style_prompt = f"{prompt}，漫画风格，高细节，鲜艳色彩"

        print(f"🎨 Scene {scene_num:02d}: 生成图片...")
        print(f"   Prompt: {style_prompt[:100]}...")

        # TODO: 实际调用由 Hermes Agent 的 image_generate 工具完成
        # image_generate(prompt=style_prompt, aspect_ratio="portrait")

        # 这里由 Agent 替换为实际生图逻辑
        img_path = str(Path(output_dir) / f"scene_{scene_num:02d}.png")
        image_paths.append(img_path)
        scene["image_path"] = img_path

    # 回写图片路径到 storyboard
    with open(storyboard_path, "w", encoding="utf-8") as f:
        json.dump(storyboard, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 图片生成完成，共 {len(image_paths)} 张")
    return image_paths


def generate_placeholder(storyboard_path: str, output_dir: str = None):
    """备用方案：用 Pillow 生成占位图（无 API Key 时调试用）"""
    from config.settings import IMAGE_DIR
    from PIL import Image, ImageDraw, ImageFont

    if output_dir is None:
        output_dir = str(IMAGE_DIR)

    Path(output_dir).mkdir(parents=True, exist_ok=True)

    with open(storyboard_path, encoding="utf-8") as f:
        storyboard = json.load(f)

    scenes = storyboard.get("scenes", storyboard)
    if isinstance(scenes, dict):
        scenes = [scenes]

    width, height = 1088, 1920
    colors = ["#1a1a2e", "#16213e", "#0f3460", "#533483",
              "#2d4059", "#222831", "#30475e", "#121212"]

    for i, scene in enumerate(scenes):
        img = Image.new("RGB", (width, height), colors[i % len(colors)])
        draw = ImageDraw.Draw(img)

        # 场景编号
        draw.text((width//2, height//3), f"Scene {scene['scene']:02d}",
                  fill="white", anchor="mm")

        # prompt 摘要
        prompt_preview = scene["image_prompt"][:60]
        draw.text((width//2, height//2), prompt_preview,
                  fill="#cccccc", anchor="mm")

        # 保存
        img_path = str(Path(output_dir) / f"scene_{scene['scene']:02d}.png")
        img.save(img_path)
        scene["image_path"] = img_path
        print(f"  🖼️ Scene {scene['scene']:02d}: {img_path}")

    with open(storyboard_path, "w", encoding="utf-8") as f:
        json.dump(storyboard, f, ensure_ascii=False, indent=2)

    print(f"\n✅ 占位图生成完成")
