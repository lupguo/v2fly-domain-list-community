# Website Architecture Design

## 1. 整体架构总览

```
┌─────────────────────────────────────────────────────────────────────┐
│                         User Browser                                │
│  ┌────────────┐  ┌──────────────────┐  ┌────────────────────────┐   │
│  │  首页       │  │  分类/文件详情页   │  │  搜索结果页            │   │
│  │  Card Grid  │  │  Geosite Detail   │  │  Search Results        │   │
│  │  + JS Filter│  │  + Reverse Refs   │  │  Name + Content Match  │   │
│  └─────┬──────┘  └────────┬──────────┘  └───────────┬────────────┘   │
│        └─────────────┬────┘─────────────────────────┘               │
└──────────────────────┼──────────────────────────────────────────────┘
                       │ HTTP (Server-Side Rendered HTML)
┌──────────────────────┼──────────────────────────────────────────────┐
│                 Flask App (webapp.py)                                │
│                      │                                              │
│  ┌───────────────────┴──────────────────────────────────────────┐   │
│  │                    Route Layer                                │   │
│  │  GET /               → index.html (categories grid)          │   │
│  │  GET /geosite/<name> → geosite.html (file detail)            │   │
│  │  GET /search?q=      → search.html (search results)          │   │
│  └───────────────────┬──────────────────────────────────────────┘   │
│                      │                                              │
│  ┌───────────────────┴──────────────────────────────────────────┐   │
│  │                 DataIndex (Singleton)                         │   │
│  │                                                               │   │
│  │  files:         dict[str, dict]     ← 1,428 parsed files     │   │
│  │  categories:    list[dict]          ← 110 category entries   │   │
│  │  reverse_index: dict[str, list]     ← who includes whom      │   │
│  │  descriptions:  dict[str, str]      ← auto-generated desc    │   │
│  │  stats:         dict                ← aggregate counters     │   │
│  │                                                               │   │
│  │  search(query) → {file_matches, content_matches}             │   │
│  └───────────────────┬──────────────────────────────────────────┘   │
│                      │ imports                                      │
│  ┌───────────────────┴──────────────────────────────────────────┐   │
│  │           domainlist.py (project root, reused)               │   │
│  │  parse_geosite_file(path) → dict                             │   │
│  │  find_data_dir() → Path                                      │   │
│  └───────────────────┬──────────────────────────────────────────┘   │
└──────────────────────┼──────────────────────────────────────────────┘
                       │ reads at startup
┌──────────────────────┼──────────────────────────────────────────────┐
│                  data/ (1,428 flat files)                            │
│  category-ads-all, category-ai-!cn, google, openai, xai, ...       │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. 文件结构

```
domain-list-community/
├── data/                           # [DATA] 1,428 geosite 域名文件 (上游维护)
│   ├── category-ads-all            #   分类文件 (~110 个)
│   ├── category-ai-!cn
│   ├── geolocation-cn
│   ├── google                      #   具体服务文件 (~1,318 个)
│   ├── openai
│   └── ...
│
├── domainlist.py                   # [SHARED] CLI 工具 & 解析库
│                                   #   parse_geosite_file() ← webapp.py 复用
│                                   #   find_data_dir()      ← webapp.py 复用
│
├── website/                        # [WEB APP] Flask 应用
│   ├── webapp.py                   #   核心: DataIndex + Routes + 描述生成
│   └── templates/
│       ├── base.html               #   布局: 导航栏、搜索框、CSS、底部统计
│       ├── index.html              #   首页: 分类卡片网格 + JS 即时过滤
│       ├── geosite.html            #   详情: includes/domains/反向引用
│       └── search.html             #   搜索: 文件名匹配 + 内容匹配
│
├── main.go                         # [BUILD] Go 程序: data/ → dlc.dat
├── .github/workflows/
│   ├── build.yml                   #   CI: push to master → build → release
│   └── test-pr.yml                 #   CI: PR → validate build
└── ...
```

---

## 3. 核心组件详解

### 3.1 DataIndex — 数据层 (启动时一次性加载)

```
启动流程 (4-Pass Pipeline, ~200ms for 1,428 files):

  Pass 1: Parse          遍历 data/ 下所有文件
  ──────────────────      调用 parse_geosite_file() 解析每个文件
  1,428 files → dict      提取 domains / full / regexp / includes / comments

  Pass 2: Reverse Index   遍历所有 includes 关系
  ──────────────────      构建反向索引: 文件 X 被哪些文件 include
  includes → reverse_map  例: "openai" → ["category-ai-!cn", "category-ai-cn"]

  Pass 3: Descriptions    为每个文件生成描述 (3-Layer Cascade)
  ──────────────────      1. 首行注释 → "Operated by Google Inc."
  name + parsed → desc    2. include 列表 → "Aggregates openai, anthropic + 13 more"
                          3. 文件名解析 → "Bank (CN)"

  Pass 4: Categories      过滤 category-* 和 geolocation-* 前缀文件
  ──────────────────      组装卡片数据: name, description, includes_count, entry_count
  files → categories[]    按名称排序
```

### 3.2 路由层

| Route | Template | 数据 | 说明 |
|-------|----------|------|------|
| `GET /` | `index.html` | `categories[]`, `stats` | 110 个分类卡片 + 首页 JS 过滤 |
| `GET /geosite/<name>` | `geosite.html` | `parsed`, `included_by[]`, `description` | 任意 geosite 文件详情 |
| `GET /search?q=` | `search.html` | `file_matches[]`, `content_matches[]` | 双维度搜索结果 |

### 3.3 搜索机制

```
用户输入 "ai"
     │
     ▼
  ┌─ Tier 1: 文件名匹配 ─────────────────────────┐
  │  遍历 1,428 个文件名, "ai" in name.lower()    │
  │  → category-ai-!cn, category-ai-cn, xai, ...  │
  └────────────────────────────────────────────────┘
     │
     ▼
  ┌─ Tier 2: 域名内容匹配 ───────────────────────────┐
  │  遍历所有文件的 domains[] + full[], "ai" in domain │
  │  → openai (openai.com), anthropic (claude.ai), ...│
  └───────────────────────────────────────────────────┘
     │
     ▼
  排序: 分类文件优先, 然后按匹配数量降序
  限制: 最多各返回 50 条
```

### 3.4 模板继承关系

```
base.html
├── <nav>  导航栏 + 全局搜索框 (form → /search)
├── <main> {% block content %}
├── <footer> 统计: 1,428 files · 35,138 domains · 110 categories
│
├── index.html    (extends base)
│   └── card-grid + <script> 客户端即时过滤 (keyup → hide/show cards)
│
├── geosite.html  (extends base)
│   └── breadcrumb → header → included_by → includes → domains → comments
│
└── search.html   (extends base)
    └── file_matches section → content_matches section
```

---

## 4. 数据更新策略

### 4.1 当前状态: 手动重启

```
data/ 文件变更 → 需要重启 Flask 进程 → DataIndex 重新加载
```

这是 MVP 的设计——DataIndex 在 `__post_init__` 中一次性加载所有数据到内存，进程生命周期内不会再读取磁盘。

### 4.2 方案 A: 热重载 API (推荐, 最小改动)

在 webapp.py 中添加一个 reload 端点:

```python
# webapp.py 中新增

@app.route("/api/reload", methods=["POST"])
def reload_data():
    """Hot-reload data index without restarting the server."""
    global idx
    idx = DataIndex(data_dir=_data_dir)
    return {"status": "ok", "stats": idx.stats}
```

**触发方式:**
- 手动: `curl -X POST http://localhost:8765/api/reload`
- Git hook: 在 `post-merge` 或 `post-checkout` 中调用
- Cron: 定时轮询

**优点:** 零停机时间, 改动极小 (3 行代码)
**缺点:** 需要主动触发, 加载期间约 200ms 阻塞

### 4.3 方案 B: 文件监听自动重载 (开发体验最好)

使用 `watchdog` 库监听 `data/` 目录变化:

```python
# webapp.py 中新增

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import threading, time

class DataReloader(FileSystemEventHandler):
    """Watch data/ directory and auto-reload on changes."""
    def __init__(self, app_reload_fn, debounce_sec=2.0):
        self._reload = app_reload_fn
        self._debounce = debounce_sec
        self._timer = None

    def on_any_event(self, event):
        # Debounce: git pull 可能一次改几百个文件, 只触发一次 reload
        if self._timer:
            self._timer.cancel()
        self._timer = threading.Timer(self._debounce, self._reload)
        self._timer.start()

def start_watcher(data_dir, reload_fn):
    observer = Observer()
    observer.schedule(DataReloader(reload_fn), str(data_dir), recursive=False)
    observer.daemon = True
    observer.start()
```

**优点:** 全自动, `git pull` 后立即生效
**缺点:** 多一个依赖 (`pip install watchdog`)

### 4.4 方案 C: GitHub Actions 自动部署 (生产环境)

扩展现有 `build.yml`，在 `data/` 变更推送到 master 后自动部署:

```yaml
# .github/workflows/deploy-website.yml

name: Deploy Website
on:
  push:
    branches: [master]
    paths: ['data/**']    # 只在 data/ 变更时触发

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6

      - name: Build static site
        run: |
          pip install flask
          cd website && python build_static.py   # 生成静态 HTML

      - name: Deploy to GitHub Pages
        uses: peaceiris/actions-gh-pages@v4
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          publish_dir: ./website/dist
```

这需要一个额外的 `build_static.py` 脚本将 Flask 应用导出为纯静态 HTML:

```python
# website/build_static.py — 将动态 Flask 转为静态 HTML

"""
遍历所有路由, 用 Flask test client 请求, 输出到 dist/ 目录
适合部署到 GitHub Pages / Netlify / 任何静态托管
"""
```

**优点:** 零运维, 免费托管, data/ push 后自动更新
**缺点:** 搜索功能需要改为纯前端 JS 实现 (或用 JSON 索引)

### 4.5 方案对比

| 方案 | 改动量 | 自动化 | 适用场景 |
|------|--------|--------|---------|
| 当前 (重启) | 0 | 手动 | 本地开发 |
| **A: Reload API** | **~10 行** | **半自动** | **本地/团队内部部署 (推荐)** |
| B: 文件监听 | ~30 行 + 依赖 | 全自动 | 长期运行的开发服务器 |
| C: 静态导出 + CI | 新文件 + workflow | 全自动 | 公开对外的生产环境 |

### 4.6 推荐路线

```
现在 (MVP)          → 方案 A: 加 /api/reload 端点 (5分钟)
                         ↓
如需长期本地跑      → 方案 B: 加 watchdog 文件监听
                         ↓
如需对外公开部署    → 方案 C: 静态导出 + GitHub Pages
```

---

## 5. 数据流全景

```
[上游社区 PR] ──merge──▶ [data/ 文件变更]
                              │
              ┌───────────────┼──────────────────┐
              ▼               ▼                  ▼
        [Go build]      [Website]          [CLI 工具]
        main.go          webapp.py          domainlist.py
              │               │                  │
              ▼               ▼                  ▼
        dlc.dat          浏览器展示          终端查询
      (二进制路由)      (HTML 页面)        (--search, --geosite)
              │
              ▼
        V2Ray/Clash
        (代理路由)
```

---

## 6. 关键设计约束

| 约束 | 原因 |
|------|------|
| 数据全量加载到内存 | 1,428 文件 × ~30 行 ≈ 40K 行, 内存占用 < 50MB, 换来 <10ms 响应 |
| 无数据库 | 数据量小且为只读, 文件系统即是数据库 |
| 服务端渲染 | MVP 不需要 SPA 复杂度, Jinja2 模板足够 |
| 复用 domainlist.py | 解析逻辑已验证, 避免重复实现 |
| 单进程 | Flask dev server, 本地使用足够; 生产环境需换 gunicorn |
