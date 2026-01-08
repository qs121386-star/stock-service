"""
API路由定义
使用FastAPI框架提供RESTful接口
"""
import logging
from typing import List, Dict, Any
from fastapi import APIRouter, HTTPException, Query, Depends, status
from ..models.stock import StockInfo, CompanyFundamentals, StockResponse
from ..services.stock_service import StockService
from ..providers.yfinance_provider_enhanced import YFinanceProviderEnhanced


logger = logging.getLogger(__name__)

# 创建路由器
router = APIRouter(prefix="/api/v1", tags=["stocks"])


# 全局provider实例（单例模式，确保缓存在所有请求间共享）
_global_provider = None


def get_global_provider() -> YFinanceProviderEnhanced:
    """
    获取全局provider实例（单例模式）

    确保缓存在所有API请求之间共享
    体现了面向对象的单例模式

    Returns:
        YFinanceProviderEnhanced: 全局provider实例
    """
    global _global_provider
    if _global_provider is None:
        # 配置增强版provider
        config = {
            'cache_ttl': 300,      # 缓存5分钟
            'max_retries': 3,      # 最多重试3次
            'retry_delay': 2,      # 重试延迟2秒
            'request_delay': 1     # 请求间隔1秒
        }
        _global_provider = YFinanceProviderEnhanced(config=config)
        logger.info("Global YFinanceProviderEnhanced instance created")
    return _global_provider


# 依赖注入：创建股票服务实例
def get_stock_service() -> StockService:
    """
    依赖注入函数，创建并返回StockService实例

    这是一个工厂函数，体现了依赖注入模式
    FastAPI会自动调用此函数并将返回值注入到路由处理函数中

    使用全局单例provider，确保缓存在所有请求间共享

    Returns:
        StockService: 股票服务实例
    """
    provider = get_global_provider()
    return StockService(provider)


@router.get("/stocks/{symbol}/basic", response_model=StockInfo)
async def get_stock_basic_info(
    symbol: str,
    service: StockService = Depends(get_stock_service)
) -> StockInfo:
    """
    获取指定股票的基本信息

    Args:
        symbol: 股票代码（如：AAPL, MSFT, TSLA）
        service: 注入的股票服务实例

    Returns:
        StockInfo: 股票基本信息

    Raises:
        HTTPException: 当股票代码无效或获取数据失败时
    """
    try:
        logger.info(f"API request: Get basic info for {symbol}")
        stock_info = service.get_stock_basic_info(symbol)
        return stock_info
    except ValueError as e:
        logger.warning(f"Invalid symbol {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid stock symbol: {symbol}"
        )
    except Exception as e:
        logger.error(f"Error getting stock info for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve stock information: {str(e)}"
        )


@router.get("/stocks/{symbol}/fundamentals", response_model=CompanyFundamentals)
async def get_company_fundamentals(
    symbol: str,
    service: StockService = Depends(get_stock_service)
) -> CompanyFundamentals:
    """
    获取指定公司的基本面信息

    Args:
        symbol: 股票代码（如：AAPL, MSFT, TSLA）
        service: 注入的股票服务实例

    Returns:
        CompanyFundamentals: 公司基本面信息

    Raises:
        HTTPException: 当股票代码无效或获取数据失败时
    """
    try:
        logger.info(f"API request: Get fundamentals for {symbol}")
        fundamentals = service.get_company_fundamentals(symbol)
        return fundamentals
    except ValueError as e:
        logger.warning(f"Invalid symbol {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid stock symbol: {symbol}"
        )
    except Exception as e:
        logger.error(f"Error getting fundamentals for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve company fundamentals: {str(e)}"
        )


@router.get("/stocks/{symbol}", response_model=StockResponse)
async def get_complete_stock_data(
    symbol: str,
    service: StockService = Depends(get_stock_service)
) -> StockResponse:
    """
    获取指定股票的完整信息（基本信息+基本面）

    Args:
        symbol: 股票代码（如：AAPL, MSFT, TSLA）
        service: 注入的股票服务实例

    Returns:
        StockResponse: 包含完整股票信息的响应对象

    Raises:
        HTTPException: 当股票代码无效或获取数据失败时
    """
    try:
        logger.info(f"API request: Get complete data for {symbol}")
        complete_data = service.get_complete_stock_data(symbol)
        return complete_data
    except ValueError as e:
        logger.warning(f"Invalid symbol {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid stock symbol: {symbol}"
        )
    except Exception as e:
        logger.error(f"Error getting complete data for {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve stock data: {str(e)}"
        )


@router.get("/stocks/{symbol}/validate")
async def validate_stock_symbol(
    symbol: str,
    service: StockService = Depends(get_stock_service)
) -> Dict[str, Any]:
    """
    验证股票代码是否有效

    Args:
        symbol: 股票代码
        service: 注入的股票服务实例

    Returns:
        Dict: 包含验证结果的字典
    """
    try:
        logger.info(f"API request: Validate symbol {symbol}")
        is_valid = service.validate_stock_symbol(symbol)
        return {
            "symbol": symbol.upper(),
            "is_valid": is_valid,
            "message": "Valid stock symbol" if is_valid else "Invalid stock symbol"
        }
    except Exception as e:
        logger.error(f"Error validating symbol {symbol}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to validate stock symbol: {str(e)}"
        )


@router.post("/stocks/compare")
async def compare_stocks(
    symbols: List[str] = Query(..., description="List of stock symbols to compare"),
    service: StockService = Depends(get_stock_service)
) -> Dict[str, Any]:
    """
    比较多个股票的基本信息

    Args:
        symbols: 股票代码列表
        service: 注入的股票服务实例

    Returns:
        Dict: 包含各股票对比信息的字典
    """
    try:
        if not symbols or len(symbols) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="At least one stock symbol is required"
            )

        if len(symbols) > 10:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot compare more than 10 stocks at once"
            )

        logger.info(f"API request: Compare stocks {symbols}")
        comparison = service.compare_stocks(symbols)
        return {
            "comparison": comparison,
            "total_stocks": len(symbols),
            "successful": sum(1 for v in comparison.values() if v is not None)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error comparing stocks {symbols}: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to compare stocks: {str(e)}"
        )


@router.get("/health")
async def health_check() -> Dict[str, str]:
    """
    健康检查接口

    Returns:
        Dict: 服务状态信息
    """
    return {
        "status": "healthy",
        "service": "Stock Information API",
        "version": "1.0.0"
    }
