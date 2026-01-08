"""
资产API路由
提供统一的资产查询接口：股票、ETF、指数、大宗商品
使用面向对象设计，支持多态
"""
import logging
from typing import Dict, Any
from fastapi import APIRouter, HTTPException, Depends, status

from ..models.base_asset import AssetType, AssetResponse
from ..models.stock import StockInfoV2, StockFundamentalsV2
from ..models.etf import ETFInfo, ETFFundamentals
from ..models.index import IndexInfo, IndexFundamentals
from ..models.commodity import CommodityInfo, CommodityFundamentals
from ..services.asset_service import AssetService
from ..providers.unified_asset_provider import UnifiedAssetProvider


logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter(prefix="/api/v2", tags=["assets"])

# 全局provider实例（单例模式）
_global_asset_provider = None


def get_global_asset_provider() -> UnifiedAssetProvider:
    """获取全局资产provider实例（单例模式）"""
    global _global_asset_provider
    if _global_asset_provider is None:
        config = {
            'cache_ttl': 300,
            'max_retries': 3,
            'retry_delay': 2,
            'request_delay': 1
        }
        _global_asset_provider = UnifiedAssetProvider(config=config)
        logger.info("Global UnifiedAssetProvider instance created")
    return _global_asset_provider


def get_asset_service() -> AssetService:
    """依赖注入：创建资产服务实例"""
    provider = get_global_asset_provider()
    return AssetService(provider)


# ==================== 股票接口 ====================

@router.get("/stocks/{symbol}/basic", response_model=StockInfoV2)
async def get_stock_info(
    symbol: str,
    service: AssetService = Depends(get_asset_service)
) -> StockInfoV2:
    """获取股票基本信息"""
    try:
        logger.info(f"API request: Get stock basic info for {symbol}")
        return service.get_asset_basic_info(symbol, AssetType.STOCK)
    except Exception as e:
        logger.error(f"Error getting stock info for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve stock information: {str(e)}"
        )


@router.get("/stocks/{symbol}/fundamentals", response_model=StockFundamentalsV2)
async def get_stock_fundamentals(
    symbol: str,
    service: AssetService = Depends(get_asset_service)
) -> StockFundamentalsV2:
    """获取股票基本面信息"""
    try:
        logger.info(f"API request: Get stock fundamentals for {symbol}")
        return service.get_asset_fundamentals(symbol, AssetType.STOCK)
    except Exception as e:
        logger.error(f"Error getting stock fundamentals for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve stock fundamentals: {str(e)}"
        )


@router.get("/stocks/{symbol}", response_model=AssetResponse)
async def get_complete_stock_data(
    symbol: str,
    service: AssetService = Depends(get_asset_service)
) -> AssetResponse:
    """获取股票完整信息"""
    try:
        logger.info(f"API request: Get complete stock data for {symbol}")
        return service.get_complete_asset_data(symbol, AssetType.STOCK)
    except Exception as e:
        logger.error(f"Error getting complete stock data for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve stock data: {str(e)}"
        )


# ==================== ETF接口 ====================

@router.get("/etfs/{symbol}/basic", response_model=ETFInfo)
async def get_etf_info(
    symbol: str,
    service: AssetService = Depends(get_asset_service)
) -> ETFInfo:
    """获取ETF基本信息"""
    try:
        logger.info(f"API request: Get ETF basic info for {symbol}")
        return service.get_asset_basic_info(symbol, AssetType.ETF)
    except Exception as e:
        logger.error(f"Error getting ETF info for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve ETF information: {str(e)}"
        )


@router.get("/etfs/{symbol}/fundamentals", response_model=ETFFundamentals)
async def get_etf_fundamentals(
    symbol: str,
    service: AssetService = Depends(get_asset_service)
) -> ETFFundamentals:
    """获取ETF基本面信息"""
    try:
        logger.info(f"API request: Get ETF fundamentals for {symbol}")
        return service.get_asset_fundamentals(symbol, AssetType.ETF)
    except Exception as e:
        logger.error(f"Error getting ETF fundamentals for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve ETF fundamentals: {str(e)}"
        )


@router.get("/etfs/{symbol}", response_model=AssetResponse)
async def get_complete_etf_data(
    symbol: str,
    service: AssetService = Depends(get_asset_service)
) -> AssetResponse:
    """获取ETF完整信息"""
    try:
        logger.info(f"API request: Get complete ETF data for {symbol}")
        return service.get_complete_asset_data(symbol, AssetType.ETF)
    except Exception as e:
        logger.error(f"Error getting complete ETF data for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve ETF data: {str(e)}"
        )


# ==================== 指数接口 ====================

@router.get("/indices/{symbol}/basic", response_model=IndexInfo)
async def get_index_info(
    symbol: str,
    service: AssetService = Depends(get_asset_service)
) -> IndexInfo:
    """获取指数基本信息"""
    try:
        logger.info(f"API request: Get index basic info for {symbol}")
        return service.get_asset_basic_info(symbol, AssetType.INDEX)
    except Exception as e:
        logger.error(f"Error getting index info for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve index information: {str(e)}"
        )


@router.get("/indices/{symbol}/fundamentals", response_model=IndexFundamentals)
async def get_index_fundamentals(
    symbol: str,
    service: AssetService = Depends(get_asset_service)
) -> IndexFundamentals:
    """获取指数基本面信息"""
    try:
        logger.info(f"API request: Get index fundamentals for {symbol}")
        return service.get_asset_fundamentals(symbol, AssetType.INDEX)
    except Exception as e:
        logger.error(f"Error getting index fundamentals for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve index fundamentals: {str(e)}"
        )


@router.get("/indices/{symbol}", response_model=AssetResponse)
async def get_complete_index_data(
    symbol: str,
    service: AssetService = Depends(get_asset_service)
) -> AssetResponse:
    """获取指数完整信息"""
    try:
        logger.info(f"API request: Get complete index data for {symbol}")
        return service.get_complete_asset_data(symbol, AssetType.INDEX)
    except Exception as e:
        logger.error(f"Error getting complete index data for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve index data: {str(e)}"
        )


# ==================== 大宗商品接口 ====================

@router.get("/commodities/{symbol}/basic", response_model=CommodityInfo)
async def get_commodity_info(
    symbol: str,
    service: AssetService = Depends(get_asset_service)
) -> CommodityInfo:
    """获取大宗商品基本信息"""
    try:
        logger.info(f"API request: Get commodity basic info for {symbol}")
        return service.get_asset_basic_info(symbol, AssetType.COMMODITY)
    except Exception as e:
        logger.error(f"Error getting commodity info for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve commodity information: {str(e)}"
        )


@router.get("/commodities/{symbol}/fundamentals", response_model=CommodityFundamentals)
async def get_commodity_fundamentals(
    symbol: str,
    service: AssetService = Depends(get_asset_service)
) -> CommodityFundamentals:
    """获取大宗商品基本面信息"""
    try:
        logger.info(f"API request: Get commodity fundamentals for {symbol}")
        return service.get_asset_fundamentals(symbol, AssetType.COMMODITY)
    except Exception as e:
        logger.error(f"Error getting commodity fundamentals for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve commodity fundamentals: {str(e)}"
        )


@router.get("/commodities/{symbol}", response_model=AssetResponse)
async def get_complete_commodity_data(
    symbol: str,
    service: AssetService = Depends(get_asset_service)
) -> AssetResponse:
    """获取大宗商品完整信息"""
    try:
        logger.info(f"API request: Get complete commodity data for {symbol}")
        return service.get_complete_asset_data(symbol, AssetType.COMMODITY)
    except Exception as e:
        logger.error(f"Error getting complete commodity data for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve commodity data: {str(e)}"
        )


# ==================== 健康检查 ====================

@router.get("/health")
async def health_check() -> Dict[str, str]:
    """健康检查接口"""
    return {
        "status": "healthy",
        "service": "Unified Asset Information API",
        "version": "2.0.0",
        "supported_assets": "stocks, etfs, indices, commodities"
    }
