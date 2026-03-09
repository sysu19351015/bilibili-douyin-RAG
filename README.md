# BiliMind：把视频收藏夹变成可对话知识库

将收藏的视频内容转成可检索、可追溯来源的个人知识库，支持：

- B站（扫码登录）
- 抖音（Cookie 登录，MVP）

前端提供收藏夹选择、入库/更新、聊天问答；后端基于 FastAPI + LangChain + ChromaDB。

---

## 当前功能

### B站（较完整）
- 扫码登录
- 读取收藏夹与视频列表
- 内容提取（摘要/字幕/ASR 兜底）
- 向量入库与语义检索问答
- 默认收藏夹整理（预览/执行/清理失效）

### 抖音（MVP）
- Cookie 登录
- 拉取“喜欢/收藏”单分组视频
- 基于标题/简介入库
- 检索问答（来源链接跳转抖音）

> 说明：抖音能力目前是 MVP，不包含“移动收藏夹内容/清理失效”等高级操作。

---

## 技术栈

- 后端：FastAPI、SQLAlchemy、httpx
- 大模型：DashScope(OpenAI Compatible) + LangChain
- 向量库：ChromaDB
- 前端：Next.js + React + Tailwind
- 数据库：SQLite

---

## 环境要求

- Python 3.9+（建议 3.10/3.11/3.12）
- Node.js 20+
- FFmpeg（建议安装并加入 PATH，B站 ASR 兜底会用到）

---

## 快速开始

### 1) 安装后端依赖

```bash
# 在项目根目录
python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
```

### 2) 配置环境变量

```bash
# 在项目根目录
cp .env.example .env
```

编辑 `.env`（至少配置这些）：

```env
DASHSCOPE_API_KEY=你的百炼Key
OPENAI_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
LLM_MODEL=qwen3-max
EMBEDDING_MODEL=text-embedding-v4
```

> 如果你的模型权限有限，可先将 `LLM_MODEL` 改为 `qwen-plus` 进行验证。

### 3) 启动后端

```bash
python -m uvicorn app.main:app --reload
```

- 后端文档：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/health

### 4) 启动前端

```bash
cd frontend
npm install
npm run dev
```

- 前端地址：http://127.0.0.1:3000

---

## 使用流程

### A. B站流程
1. 打开前端，点击“登录”
2. 选择 `B站扫码`
3. 登录后勾选收藏夹
4. 点击“入库/更新”
5. 在聊天区提问

### B. 抖音流程（MVP）
1. 打开前端，点击“登录”
2. 选择 `抖音Cookie`
3. 粘贴完整 Cookie 并登录
4. 勾选分组并点击“入库/更新”
5. 在聊天区提问

---

## 如何获取抖音 Cookie

1. 浏览器访问 `https://www.douyin.com` 并登录
2. 按 `F12` 打开开发者工具，切到 `Network`
3. 刷新页面，找到任意 `douyin.com/aweme/...` 请求（例如 `aweme/favorite`）
4. 在 `Request Headers` 中找到 `cookie: ...`
5. 复制 `cookie:` 后面的整段字符串，粘贴到登录弹窗

注意：
- 必须是“完整 Cookie 串”，不是单个字段
- Cookie 会过期，失效后需要重新复制
- 不要把 Cookie 提交到仓库或分享给他人

---

## API 概览

### 认证
- `GET /auth/qrcode`：B站登录二维码
- `GET /auth/qrcode/poll/{qrcode_key}`：B站扫码轮询
- `POST /auth/douyin/cookie`：抖音 Cookie 登录（MVP）
- `GET /auth/session/{session_id}`：会话检查
- `DELETE /auth/session/{session_id}`：退出

### 收藏夹
- `GET /favorites/list`
- `GET /favorites/{media_id}/videos`
- `GET /favorites/{media_id}/all-videos`

### 知识库
- `POST /knowledge/build`
- `GET /knowledge/build/status/{task_id}`
- `GET /knowledge/folders/status`
- `POST /knowledge/folders/sync`
- `GET /knowledge/stats`

### 对话
- `POST /chat/ask`
- `POST /chat/ask/stream`
- `POST /chat/search`

---

## 常见问题

### 1) `invalid_api_key`
说明大模型 Key 无效或未生效。

排查：
- 检查 `.env` 中 `DASHSCOPE_API_KEY`
- 重启后端
- 确认 `OPENAI_BASE_URL` 指向百炼兼容地址

### 2) 抖音 Cookie 登录失败（400）
说明 Cookie 缺失、过期或风控拦截。

排查：
- 重新登录抖音网页版后复制完整 Cookie
- 确认粘贴的是 `Request Headers` 里的完整 `cookie`
- 避免复制时丢失分号或等号

### 3) B站 ASR 报错 / 音频不可达
- 请确保 FFmpeg 已安装并在 PATH 中
- 部分音频直链受鉴权/地区限制，系统会尝试本地兜底流程

---

## 目录结构

```text
bilibili-rag/
├─ app/
│  ├─ routers/          # auth/favorites/knowledge/chat
│  ├─ services/         # bilibili/douyin/asr/rag 等
│  ├─ config.py
│  ├─ database.py
│  └─ main.py
├─ frontend/            # Next.js 前端
├─ test/                # 诊断脚本
├─ requirements.txt
└─ README.md
```

---

## 免责声明

本项目仅供学习与技术研究。请遵守目标平台协议与适用法律法规，勿用于未授权用途。

## License

MIT
