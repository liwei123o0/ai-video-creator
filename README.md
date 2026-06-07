# AI Video Creator 🎬

AI **短剧** + AI **漫剧** 一键创作流水线。

## 目录结构

```
ai-video-creator/
├── docs/                      # 短剧创作文档（每个环节独立文件）
│   ├── 01-选题策划/            # 选题方案、市场分析
│   ├── 02-剧本创作/            # 人物小传、剧本、对白
│   ├── 03-视觉设定/            # 角色形象、场景风格、色板
│   └── 04-分镜拆解/            # 分镜表、镜头语言
├── scripts/                   # 自动化脚本
│   ├── pipeline.py            # 视频流水线编排
│   ├── storyboard.py          # 分镜脚本生成
│   ├── generate_images.py     # 批量生图 (Agnes)
│   ├── generate_voice.py      # 配音 (edge-tts)
│   └── compose_video.py       # 视频合成 (moviepy)
├── config/
│   └── settings.py            # 配置管理
├── assets/                    # 当前短剧相关素材
│   ├── images/                # 生成图片（按场景组织）
│   ├── audio/                 # 配音片段
│   └── bgm/                   # 背景音乐
├── output/                    # 最终成片
├── data/                      # 旧流水线的分镜/图片/音频（兼容旧版）
│   ├── storyboards/
│   ├── images/
│   ├── audio/
│   ├── bgm/
│   └── output/
├── .env.example
└── README.md
```

## 短剧创作全流程

```
选题策划 → 剧本创作 → 视觉设定 → 分镜拆解 → 素材生成 → 剪辑合成 → 审核迭代 → 发布推广
│          │           │          │          │          │          │          │
└─ docs/01  └─ docs/02  └─ docs/03 └─ docs/04  └─ assets/ └─ output/ └─ 讨论   └─ 视频号
```

每个新建短剧项目，在 `docs/` 下按环节逐步产出文件。

## 快速开始

```bash
# 依赖
pip install edge-tts moviepy Pillow python-dotenv

# 配置
cp .env.example .env
# 编辑 .env 填入 AGNES_IMAGE_KEY

# 新短剧：从选题策划开始
```

## 技术栈

- **生图**: Agnes AI (image_gen.provider=agnes)
- **配音**: edge-tts (免费，无需 API Key)
- **合成**: moviepy v2 + FFmpeg
- **BGM**: 本地文件 / Suno API (可选)
