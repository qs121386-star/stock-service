"""
启动股票信息API服务器

使用方法:
    python start_server.py

或指定端口:
    python start_server.py --port 8080
"""
import sys
import os
import uvicorn


def main():
    """启动服务器"""
    # 设置端口
    port = 8000
    if len(sys.argv) > 1:
        if sys.argv[1] == "--port" and len(sys.argv) > 2:
            try:
                port = int(sys.argv[2])
            except ValueError:
                print(f"错误: 无效的端口号 '{sys.argv[2]}'")
                sys.exit(1)

    print("=" * 60)
    print("股票信息API服务器")
    print("=" * 60)
    print(f"启动服务器在端口: {port}")
    print(f"访问 API 文档: http://localhost:{port}/docs")
    print(f"访问 ReDoc: http://localhost:{port}/redoc")
    print(f"健康检查: http://localhost:{port}/api/v1/health")
    print("=" * 60)
    print("\n按 CTRL+C 停止服务器\n")

    # 启动服务器
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )


if __name__ == "__main__":
    main()
