FROM python:3.12-slim

WORKDIR /app

# 安装 MCP 和 Google API 依赖
RUN pip install --no-cache-dir mcp google-api-python-client google-auth-httplib2 google-auth-oauthlib

# 复制脚本和凭证
COPY server.py .
COPY credentials.json .

# 启动服务器 (stdio 模式)
CMD ["python", "server.py"]