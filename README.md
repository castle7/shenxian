# 神话人物图谱

基于 FastAPI + D3.js 的神话人物关系图谱可视化项目。前端页面通过后端 API 读取人物、关系与统计数据。

## 项目结构

- `api/main.py` — FastAPI 服务，提供 `/api/*` 接口，并挂载 `web/` 与 `data/`
- `web/` — 前端页面（力导向图、关系图、矩阵图、桑基图、统计页）
- `data/` — 人物、关系、搜索索引 JSON 数据
- `scripts/` — 数据处理与校验脚本

## 本地运行

需要 Python 3.10+。

```bash
pip install -r requirements.txt
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

浏览器访问 http://localhost:8000 。

## 在线部署

项目包含 FastAPI 后端，**不能用 GitHub Pages 做纯静态部署**，需要使用支持 Python 的平台。仓库已提供以下配置：

- `requirements.txt` — 依赖清单
- `Procfile` — 通用启动命令（Railway / Heroku 等）
- `render.yaml` — Render Blueprint 配置

### 方式一：Render

1. 登录 [Render](https://render.com)，点击 **New + → Blueprint**。
2. 连接本 GitHub 仓库，Render 会读取 `render.yaml`。
3. 确认服务信息后点击 **Apply**，等待部署完成。
4. 打开分配的 `onrender.com` 域名即可访问。

### 方式二：Railway

1. 登录 [Railway](https://railway.app)，点击 **New Project → Deploy from GitHub repo**。
2. 选择本仓库，Railway 会自动识别 `requirements.txt` 和 `Procfile`。
3. 部署完成后，在 Settings → Networking 生成公开域名。
4. 打开生成的域名即可访问。

> 平台生成域名后，前端页面、API 与数据文件均由同一个 FastAPI 服务提供，无需额外配置跨域。
