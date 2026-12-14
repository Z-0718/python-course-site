# Python 程序设计 · 课程网站

课程设计第八题「课程内容展示（100）」的完整实现：基于 Flask + Jinja2 的课程网站，包含章节内容介绍、课后练习、综合练习与可交互的课程知识图谱。

## 一、功能清单

| 模块 | 实现内容 |
| --- | --- |
| 首页 | Hero 区、课程数据看板、四阶段学习路径、16 章章节卡片、练习入口 |
| 章节内容 | 16 章 × 60 个模块 × 382 个知识点；学习目标、模块讲解、代码示例（可复制）、运行结果、本章小结、上下章切换、目录高亮 |
| 课堂案例 | 参考课程 PPT 整理 6 个课堂实例（温度转换、turtle、进度条、蒙特卡洛、函数复用、文件数据），按知识点归入章节 |
| 课后练习 | 每章 4 题（3 单选 + 1 填空），服务端判分、逐题反馈与解析、历史最好成绩、答题导航 |
| 综合练习 | 20 道跨章节单选题、20 分钟倒计时、自动交卷、满分 100 分、错题解析、成绩记录 |
| 知识图谱 | 500 个实体、1032 条关系，可缩放、搜索、点击高亮；支持按章节深链定位（`/graph?domain=D08`） |
| 搜索 | 按章节、模块、知识点搜索，结果聚合展示 |
| 体验 | 响应式布局、深浅色主题、移动端导航、代码复制、打印样式、键盘可访问 |

章节页同时承担“课程博客”的角色：按章组织图文讲解与代码示例，读完后可一键进入本章练习或知识图谱，形成「博客 → 主页 → 知识图谱」的浏览闭环。

## 二、快速开始

环境要求：Python 3.10 及以上。

### 方式一：双击启动（Windows）

双击项目根目录的 `start.bat`，脚本会自动创建 `.venv`、安装依赖并打开浏览器。

如果 `python` 没有加入 PATH，脚本会自动搜索 `%LocalAppData%\Programs\Python\Python*` 和 `py` 启动器。

### 方式二：命令行

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate      # macOS / Linux
pip install -r requirements.txt
python app.py
```

浏览器访问 <http://127.0.0.1:5000>。

> 不安装 Python 也可以先打开 `preview/index.html` 查看静态页面效果（不含服务端判分）。

## 三、目录结构

```text
python-course-site/
├─ app.py                    # Flask 入口：路由、判分、搜索、错误处理
├─ run_server.py             # 非调试模式启动（本地演示）
├─ requirements.txt
├─ start.bat                 # Windows 一键启动
├─ data/
│  ├─ site.json              # 站点标题与文案
│  ├─ site_stats.json        # 首页统计数据
│  ├─ chapters.json          # 16 章内容（模块 / 知识点 / 示例 / 小结）
│  ├─ exercises.json         # 64 道课后练习
│  ├─ comprehensive.json     # 20 道综合练习
│  └─ cases.json             # 参考课堂 PPT 整理的 6 个课堂案例
├─ templates/
│  ├─ base.html              # 基础模板（Jinja2 继承母版）
│  ├─ _nav.html / _footer.html
│  ├─ index.html             # 首页
│  ├─ chapter.html           # 章节详情
│  ├─ cases.html             # 课堂案例
│  ├─ exercises.html         # 课后练习
│  ├─ comprehensive.html     # 综合练习
│  ├─ graph.html             # 知识图谱
│  ├─ search.html            # 搜索结果
│  └─ error.html             # 404 / 500
├─ static/
│  ├─ css/site.css           # 全部样式（含深色主题、响应式、打印）
│  ├─ js/site.js             # 主题、导航、复制、目录高亮
│  ├─ js/quiz.js             # 倒计时、答题进度、交卷确认
│  ├─ img/favicon.svg
│  └─ kg/index.html          # 独立知识图谱（离线可用）
├─ tests/
│  ├─ test_data.py           # 数据完整性测试
│  └─ test_app.py            # 路由与判分冒烟测试
└─ preview/                  # 静态预览（无需 Python 即可打开）
```

## 四、路由一览

| 路由 | 方法 | 说明 |
| --- | --- | --- |
| `/` | GET | 首页 |
| `/chapter/<id>` | GET | 章节详情（1–16） |
| `/chapter/<id>/exercises` | GET / POST | 课后练习；POST 判分 |
| `/comprehensive` | GET / POST | 综合练习；POST 判分 |
| `/graph` | GET | 知识图谱，可带 `?domain=D08` |
| `/search` | GET | 搜索，参数 `q` |
| `/health` | GET | 健康检查（部署用） |

## 五、数据说明

- `chapters.json` 由课程知识图谱（16 个领域、60 个模块、382 个知识点）转换而来，每个知识点都带有中文释义与难度等级。
- 练习答案只保存在服务端 JSON 中，页面不会输出正确答案；提交后才返回逐题解析对象。
- 填空题判分忽略大小写与空白，并支持多个可接受答案。
- 练习成绩保存在 Flask session 中，首页与章节页会显示历史最好成绩。
- 章节中的示例代码用于教学展示，部分示例需要 `requests`、`pandas` 等第三方库；**网站本身运行只需要 Flask**。

### 课堂 PPT 案例对照

课堂案例仅作“适度参考”，用课程 PPT 中的典型例子补充章节内容，不改变原有 16 章结构：

| PPT 课次 | 课堂案例 | 对应章节 |
| --- | --- | --- |
| 第 2 次课 | 温度转换（input / eval / 分支） | 第 2 章 基础语法 |
| 第 3 次课 | turtle 同心圆 | 第 10 章 常用标准库 |
| 第 5 次课 | 文本进度条 | 第 3 章 数据类型 |
| 第 6 次课 | 蒙特卡洛求 π | 第 4 章 流程控制 |
| 第 10 次课 | 高阶函数与代码复用 | 第 5 章 函数与编程范式 |
| 第 11 次课 | CSV 文件写入 | 第 9 章 文件与数据持久化 |

## 六、评分点对照

| 考核点 | 实现位置 |
| --- | --- |
| 页面布局 / 页面设计 | `base.html` 统一母版 + `site.css` 栅格、卡片、响应式；首页、章节页、练习页布局各异但风格统一 |
| Web 框架 | Flask 路由、模板渲染、表单处理、错误处理、session |
| 模板引擎 | Jinja2 继承（`extends`）、块（`block`）、包含（`include`）、循环、条件 |
| 文件管理 | `data / templates / static / tests` 分层；静态资源统一 `url_for` 引用 |
| 章节基本介绍 | `chapters.json` + `chapter.html`：目标、模块、知识点、示例、小结 |
| 课后练习 | `exercises.json` + `exercises.html` + `grade_questions()` |
| 综合练习 | `comprehensive.json` + `comprehensive.html` + `quiz.js` 倒计时 |
| 可视结果 / 界面交互 | 知识图谱缩放下钻、主题切换、代码复制、目录高亮、答题进度、自动交卷 |
| 部署 | `start.bat`、`requirements.txt`、README、waitress 说明 |

### 实现流程（对应 PPT 的页面布局）

| 环节 | 本项目做法 |
| --- | --- |
| 获取模板 → 页面设计 | 自行设计课程站视觉稿，沉淀为 `base.html` 母版与 `site.css` 设计令牌 |
| 定制修改 | 章节卡片、知识点列表、答题卡、图谱容器等组件化样式 |
| 动态渲染 | Flask 读取 JSON → Jinja2 循环/条件渲染 → 生成 HTML |
| 界面交互 | 主题切换、移动导航、代码复制、目录高亮、答题进度、倒计时自动交卷 |
| 部署 | `start.bat` 一键启动；生产环境使用 waitress |

> 为避免答辩现场断网导致样式或脚本加载失败，前端未依赖任何 CDN；布局借鉴 LayUI 的栅格与卡片模式，全部样式与交互均本地化。

## 七、知识图谱

知识图谱页内嵌 `static/kg/index.html`，数据已内联，不依赖网络：

- 总览：16 个学习领域按课程顺序环形排列，连线表示跨领域关系强度；
- 下钻：点击领域进入模块—知识点布局，滚轮缩放、拖动画布；
- 检索：支持检索 500 个实体，点击结果自动定位；
- 深链：`/graph?domain=D08` 会直接定位到「异常处理与调试」。

图谱统计：500 个实体（16 领域 / 60 模块 / 382 知识点 / 16 项目 / 26 易错点），1032 条关系（包含 484、前置 314、相关 112、实践 54、易错 41、对比 27），跨领域关系 119 条。

## 八、测试

```bash
python -m unittest discover -s tests -v
```

- `test_data.py`：章节数量、题目数量、选项与答案合法性、统计数据一致性；
- `test_app.py`：首页、章节、404、搜索、图谱、课后练习满分、综合练习满分、健康检查。

## 九、部署

### 方案 A：Render（推荐，免费，公网地址）

项目已包含 `render.yaml`，支持 Blueprint 一键部署：

1. 把整个项目推送到 GitHub 仓库；
2. 登录 Render → **New → Blueprint** → 选择该仓库；
3. Render 自动读取 `render.yaml`，构建完成后得到 `https://xxx.onrender.com`。

免费实例闲置一段时间会休眠，首次访问通常需要等待 30–60 秒。

### 方案 B：Docker（任意云主机）

```bash
docker build -t python-course-site .
docker run -p 7860:7860 python-course-site
```

容器内使用 waitress，访问 `http://127.0.0.1:7860`。

### 方案 C：PythonAnywhere

1. 上传并解压项目压缩包；
2. 打开 Bash 控制台执行 `pip install --user -r requirements.txt`；
3. 在 **Web → Add a new web app → Flask** 中把 WSGI 文件设置为：

```python
import sys
path = "/home/你的用户名/python-course-site"
if path not in sys.path:
    sys.path.insert(0, path)

from app import app as application
```

### 本地生产模式

```bash
python run_server.py
# 或
python -m waitress --listen=127.0.0.1:8000 app:app
```

### 临时公网演示（无需注册）

先启动本地服务，然后双击 `start-public.bat`，保持窗口打开；终端会输出一个 `https://...` 临时地址，可直接发给老师。关闭窗口后地址失效。

若 `localhost.run` 不可用，也可以安装 Cloudflare Tunnel 后执行：

```bash
cloudflared tunnel --url http://127.0.0.1:5000
```

如需修改会话密钥，设置环境变量 `COURSE_SECRET` 后再启动。

## 十、演示与截图建议

`screenshots/` 目录已包含 8 张基于实际页面渲染的截图：首页、章节页、课后练习（判分态）、综合练习（结果页）、知识图谱、深色主题、窄屏响应式、课堂案例，可直接插入课程设计报告。

答辩/提交报告时建议按以下顺序演示，并截取 5 张图：

1. 首页：Hero + 数据看板 + 章节卡片；
2. 章节页：学习目标 + 知识点列表 + 代码示例；
3. 课后练习：提交后的得分环 + 逐题解析；
4. 综合练习：倒计时 + 答题进度；
5. 知识图谱：领域总览 + 下钻后的知识点关系。

## 十一、常见问题

| 现象 | 原因与处理 |
| --- | --- |
| `python` 不是内部命令 | 安装 Python 时未勾选 Add to PATH，重新安装或使用完整路径 |
| 5000 端口被占用 | 修改 `app.py` 末尾的端口，或先关闭占用端口的程序 |
| 中文乱码 | 所有文件均以 UTF-8 保存；Windows 终端建议执行 `chcp 65001` |
| 静态资源 404 | 检查是否通过 `url_for('static', ...)` 引用，且文件位于 `static/` 下 |
| 修改模板不生效 | 开发模式默认自动重载；生产模式需重启 waitress |
| 练习成绩不显示 | 成绩保存在 session，清理浏览器 Cookie 后会重置 |
