"""WSGI 入口：供 gunicorn / waitress / 云平台调用。"""

from app import app

__all__ = ["app"]
