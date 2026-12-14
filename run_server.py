"""以非调试模式启动课程网站（适合本地演示）。"""

from app import app


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
