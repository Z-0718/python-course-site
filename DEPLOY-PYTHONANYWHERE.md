# 用 PythonAnywhere 发布公网课程网站（无需 GitHub）

## 1. 注册

打开 <https://www.pythonanywhere.com/>，选择 **Create a Beginner account**（免费），用邮箱注册。没有 GitHub 也可以。

## 2. 上传项目

1. 登录后打开 **Files**；
2. 进入 `/home/你的用户名/`；
3. 上传 `python-course-site.zip`；
4. 打开 **Consoles → Bash**，执行：

```bash
cd ~
unzip -o python-course-site.zip
cd python-course-site
pip install --user -r requirements.txt
```

## 3. 创建 Web 应用

1. 打开 **Web → Add a new web app**；
2. 选择 **Flask**，Python 版本选 3.12；
3. 创建完成后，找到 **WSGI configuration file**，点进去；
4. 清空原内容，粘贴 `pythonanywhere_wsgi.py` 的内容，并把 `YOUR_USERNAME` 改成你的用户名；
5. 保存。

## 4. 重新加载

回到 **Web** 页面，点绿色的 **Reload** 按钮。

访问：

```text
https://你的用户名.pythonanywhere.com
```

## 5. 常见问题

| 现象 | 处理 |
| --- | --- |
| `ModuleNotFoundError: No module named 'app'` | 检查 WSGI 里的 `path` 是否指向解压后的项目目录 |
| 静态文件 404 | PythonAnywhere 免费版需要通过 `/static/` 映射；本项目使用 Flask `static` 目录，通常无需额外配置 |
| 500 错误 | 打开 **Web → Error log** 查看具体报错，把最后 20 行发给 Codex |
| 修改代码不生效 | 每次修改后在 Web 页面点 **Reload** |

## 6. 备选：Render

Render 需要 GitHub 仓库。项目已自带 `render.yaml`，有 GitHub 后可以直接 **New → Blueprint** 一键部署。
