"""
FastAPI应用主入口

启动和配置FastAPI应用
"""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from .api.routes import router as v1_router
from .api.asset_routes import router as v2_router
from .api.v2.search import router as v2_search_router
from .api.v2.timeseries import router as v2_timeseries_router
from .api.v2.market_state import router as v2_market_state_router
from .api.v2.unified_asset import router as v2_unified_asset_router
from . import __version__, __description__


# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理

    Args:
        app: FastAPI应用实例
    """
    # 启动时执行
    logger.info("Starting Stock Information Service...")
    logger.info(f"Service version: {__version__}")
    yield
    # 关闭时执行
    logger.info("Shutting down Stock Information Service...")


# 创建FastAPI应用实例
app = FastAPI(
    title="Stock Information API",
    description=__description__,
    version=__version__,
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# 配置CORS中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应该设置具体的域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 全局异常处理器
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """
    全局异常处理

    Args:
        request: 请求对象
        exc: 异常对象

    Returns:
        JSONResponse: 错误响应
    """
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "message": str(exc)
        }
    )


# 注册路由
app.include_router(v1_router)  # V1 API - 旧版股票接口
app.include_router(v2_router)  # V2 API - 新版统一资产接口
app.include_router(v2_search_router)  # V2 API - 搜索接口
app.include_router(v2_timeseries_router)  # V2 API - K线数据接口
app.include_router(v2_market_state_router)  # V2 API - 市场状态接口
app.include_router(v2_unified_asset_router)  # V2 API - 统一资产查询接口


# 根路径
@app.get("/")
async def root():
    """
    根路径接口

    Returns:
        Dict: 服务信息
    """
    return {
        "service": "Unified Asset Information API",
        "version": __version__,
        "description": __description__,
        "docs": "/docs",
        "api_v1": "/api/v1/health (股票接口)",
        "api_v2": "/api/v2/health (统一资产接口)",
        "supported_assets": ["stocks", "etfs", "indices", "commodities"]
    }


if __name__ == "__main__":
    import uvicorn

    # 启动应用
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # 开发模式，生产环境应设为False
        log_level="info"
    )
