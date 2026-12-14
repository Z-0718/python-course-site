"""PythonAnywhere WSGI 配置模板。

使用方法：
1. 把本文件内容粘贴到 PythonAnywhere 的 WSGI 配置文件中；
2. 把 YOUR_USERNAME 改成你的 PythonAnywhere 用户名；
3. 如果项目目录不叫 python-course-site，同步修改 path。
"""

import sys

path = "/home/YOUR_USERNAME/python-course-site"
if path not in sys.path:
    sys.path.insert(0, path)

from app import app as application  # noqa: E402
