# AI Video Creator 🎬

AI 短剧 + AI 漫剧一键创作流水线。

## 完整流程

```
输入: 故事主题
  ↓
① 分镜脚本 (LLM)    →  剧情 + 画面描述 + 台词
② 批量生图 (Agnes)   →  每场景一张漫画风格图
③ 配音 (edge-tts)   →  每场景一段语音
④ 视频合成 (moviepy) →  Ken Burns + 转场 + BGM
  ↓
输出: 短视频 (.mp4)
```

## 项目结构

```
ai-video-creator/
├── scripts/
│   ├── pipeline.py           ← 流水线编排入口
│   ├── storyboard.py         ← 分镜脚本生成
│   ├── generate_images.py    ← 批量生图
│   ├── generate_voice.py     ← 配音生成 (edge-tts)
│   └── compose_video.py      ← 视频合成 (moviepy)
├── config/
│   └── settings.py           ← 配置管理
├── data/
│   ├── storyboards/          ← 分镜脚本 JSON
│   ├── images/               ← 生成图片
│   ├── audio/                ← 配音片段
│   ├── bgm/                  ← 背景音乐
│   └── output/               ← 最终视频
├── .env.example              ← API Key 配置模板
└── README.md
```

## 快速开始

### 1. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env 填入 AGNES_IMAGE_KEY
```

### 2. 安装依赖

```bash
pip install edge-tts moviepy Pillow python-dotenv
```

### 3. 在 Hermes Agent 中创作

> "帮我做一个AI漫剧，主题是xxx，8个场景"

Hermes 会自动执行全流程。

### 4. CLI 执行

```bash
python3 scripts/pipeline.py run --topic "程序员穿越到古代当军师" --scenes 8
```

## 支持的画面风格

| 风格 | 适用场景 |
|------|---------|
| comic | 搞笑漫剧、日常 |
| anime | 日系动漫风格 |
| ink_wash | 古风、水墨 |
| american_comic | 美式漫画、硬朗 |
| chibi | Q版可爱风 |

## 技术栈

- **生图**: Agnes AI (image_gen.provider=agnes)
- **配音**: edge-tts (免费，无需 API Key)
- **合成**: moviepy v2 + FFmpeg
- **BGM**: 本地文件 / Suno API (可选)
