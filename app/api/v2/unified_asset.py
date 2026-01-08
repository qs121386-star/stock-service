"""
统一资产查询 API
提供单一端点查询任何类型资产（股票、ETF、指数、大宗商品）
自动检测资产类型并返回完整信息（基本信息 + 基本面数据）
"""
import logging
from typing import Optional, Dict, Any
from datetime import datetime
from fastapi import APIRouter, Path, HTTPException
from pydantic import BaseModel, Field
import yfinance as yf

from ...models.base_asset import AssetType
from ...utils.exchange_mapping import get_exchange_full_name

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v2", tags=["unified-asset"])


# ==================== 响应模型 ====================

class BaseAssetInfoResponse(BaseModel):
    """基础资产信息响应"""
    symbol: str = Field(..., description="资产代码")
    name: Optional[str] = Field(None, description="资产名称")
    exchange: Optional[str] = Field(None, description="交易所简称")
    exchange_full_name: Optional[str] = Field(None, description="交易所全称")
    currency: Optional[str] = Field(None, description="货币")
    current_price: Optional[float] = Field(None, description="当前价格")
    previous_close: Optional[float] = Field(None, description="前收盘价")
    open_price: Optional[float] = Field(None, description="开盘价")
    day_high: Optional[float] = Field(None, description="日最高价")
    day_low: Optional[float] = Field(None, description="日最低价")
    volume: Optional[int] = Field(None, description="成交量")
    change_amount: Optional[float] = Field(None, description="涨跌额")
    change_percent: Optional[float] = Field(None, description="涨跌幅(%)")

    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "AAPL",
                "name": "Apple Inc.",
                "exchange": "NMS",
                "exchange_full_name": "NASDAQ Global Select Market",
                "currency": "USD",
                "current_price": 150.25,
                "previous_close": 149.80,
                "open_price": 150.00,
                "day_high": 151.50,
                "day_low": 149.50,
                "volume": 50000000,
                "change_amount": 0.45,
                "change_percent": 0.30
            }
        }


class UnifiedAssetResponse(BaseModel):
    """统一资产响应模型"""
    asset_type: str = Field(..., description="资产类型: STOCK, ETF, INDEX, COMMODITY")
    basic: BaseAssetInfoResponse = Field(..., description="基础信息")
    fundamentals: Optional[Dict[str, Any]] = Field(None, description="基本面数据(JSON)")
    timestamp: datetime = Field(default_factory=datetime.now, description="查询时间")

    class Config:
        json_schema_extra = {
            "example": {
                "asset_type": "STOCK",
                "basic": {
                    "symbol": "AAPL",
                    "name": "Apple Inc.",
                    "current_price": 150.25,
                    "change_percent": 0.30
                },
                "fundamentals": {
                    "market_cap": 2500000000000,
                    "pe_ratio": 25.5,
                    "sector": "Technology",
                    "industry": "Consumer Electronics"
                },
                "timestamp": "2026-01-11T12:00:00"
            }
        }


# ==================== 资产类型检测 ====================

def detect_asset_type(symbol: str, info: dict) -> AssetType:
    """
    自动检测资产类型

    Args:
        symbol: 资产代码
        info: yfinance返回的info字典

    Returns:
        AssetType: 检测到的资产类型
    """
    quote_type = info.get('quoteType', '').upper()

    # 根据quoteType判断
    if quote_type == 'EQUITY':
        return AssetType.STOCK
    elif quote_type == 'ETF':
        return AssetType.ETF
    elif quote_type == 'INDEX':
        return AssetType.INDEX
    elif quote_type in ('FUTURE', 'COMMODITY'):
        return AssetType.COMMODITY

    # 根据symbol模式推断
    symbol_upper = symbol.upper()
    if symbol_upper.startswith('^'):
        return AssetType.INDEX
    elif '=F' in symbol_upper or '=X' in symbol_upper:
        return AssetType.COMMODITY

    # 默认为股票
    return AssetType.STOCK


def calculate_change(current_price: Optional[float], previous_close: Optional[float]):
    """计算涨跌额和涨跌幅"""
    if current_price is None or previous_close is None or previous_close == 0:
        return None, None
    change_amount = current_price - previous_close
    change_percent = (change_amount / previous_close) * 100
    return round(change_amount, 4), round(change_percent, 4)


# ==================== 基本信息提取 ====================

def extract_basic_info(symbol: str, info: dict) -> BaseAssetInfoResponse:
    """提取基础信息（所有资产类型共用）"""
    current_price = info.get('currentPrice') or info.get('regularMarketPrice')
    previous_close = info.get('previousClose') or info.get('regularMarketPreviousClose')
    change_amount, change_percent = calculate_change(current_price, previous_close)

    exchange_code = info.get('exchange')
    exchange_full_name = get_exchange_full_name(exchange_code) if exchange_code else None

    return BaseAssetInfoResponse(
        symbol=symbol.upper(),
        name=info.get('longName') or info.get('shortName'),
        exchange=exchange_code,
        exchange_full_name=exchange_full_name,
        currency=info.get('currency'),
        current_price=current_price,
        previous_close=previous_close,
        open_price=info.get('open') or info.get('regularMarketOpen'),
        day_high=info.get('dayHigh') or info.get('regularMarketDayHigh'),
        day_low=info.get('dayLow') or info.get('regularMarketDayLow'),
        volume=info.get('volume') or info.get('regularMarketVolume'),
        change_amount=change_amount,
        change_percent=change_percent
    )


# ==================== 基本面信息提取 ====================

def extract_stock_fundamentals(info: dict, ticker: yf.Ticker) -> Dict[str, Any]:
    """提取股票基本面信息"""
    fundamentals = {
        # 公司信息
        "company_name": info.get('longName'),
        "sector": info.get('sector'),
        "industry": info.get('industry'),
        "market_cap": info.get('marketCap'),

        # 估值指标
        "pe_ratio": info.get('trailingPE'),
        "forward_pe": info.get('forwardPE'),
        "pb_ratio": info.get('priceToBook'),
        "ps_ratio": info.get('priceToSalesTrailing12Months'),
        "peg_ratio": info.get('pegRatio'),

        # 盈利能力
        "profit_margin": info.get('profitMargins'),
        "operating_margin": info.get('operatingMargins'),
        "return_on_assets": info.get('returnOnAssets'),
        "return_on_equity": info.get('returnOnEquity'),

        # 财务指标
        "total_revenue": info.get('totalRevenue'),
        "revenue_per_share": info.get('revenuePerShare'),
        "earnings_per_share": info.get('trailingEps'),
        "total_debt": info.get('totalDebt'),
        "total_cash": info.get('totalCash'),
        "debt_to_equity": info.get('debtToEquity'),
        "current_ratio": info.get('currentRatio'),

        # 股息
        "dividend_rate": info.get('dividendRate'),
        "dividend_yield": info.get('dividendYield'),
        "payout_ratio": info.get('payoutRatio'),

        # 其他
        "book_value": info.get('bookValue'),
        "beta": info.get('beta'),
        "fifty_two_week_high": info.get('fiftyTwoWeekHigh'),
        "fifty_two_week_low": info.get('fiftyTwoWeekLow')
    }

    # 移除None值
    return {k: v for k, v in fundamentals.items() if v is not None}


def extract_etf_fundamentals(info: dict, ticker: yf.Ticker) -> Dict[str, Any]:
    """提取ETF基本面信息"""
    fundamentals = {
        # ETF特有信息
        "category": info.get('category'),
        "net_asset_value": info.get('navPrice'),
        "total_assets": info.get('totalAssets'),
        "expense_ratio": info.get('annualReportExpenseRatio'),
        "inception_date": info.get('fundInceptionDate'),
        "ytd_return": info.get('ytdReturn'),

        # 通用指标
        "average_volume": info.get('averageVolume'),
        "pe_ratio": info.get('trailingPE'),
        "beta": info.get('beta'),
        "fifty_two_week_high": info.get('fiftyTwoWeekHigh'),
        "fifty_two_week_low": info.get('fiftyTwoWeekLow')
    }

    return {k: v for k, v in fundamentals.items() if v is not None}


def extract_index_fundamentals(info: dict, ticker: yf.Ticker) -> Dict[str, Any]:
    """提取指数基本面信息"""
    fundamentals = {
        # 指数特有信息
        "index_value": info.get('currentPrice') or info.get('regularMarketPrice'),
        "market_status": info.get('marketState'),
        "ytd_return": info.get('ytdReturn'),

        # 成分股信息
        "components_count": info.get('componentsCount'),
        "market_cap": info.get('marketCap'),

        # 通用指标
        "average_pe": info.get('trailingPE'),
        "average_dividend_yield": info.get('dividendYield'),
        "fifty_two_week_high": info.get('fiftyTwoWeekHigh'),
        "fifty_two_week_low": info.get('fiftyTwoWeekLow')
    }

    return {k: v for k, v in fundamentals.items() if v is not None}


def extract_commodity_fundamentals(symbol: str, info: dict, ticker: yf.Ticker) -> Dict[str, Any]:
    """提取大宗商品基本面信息"""
    # 检测商品类型
    name = (info.get('longName') or info.get('shortName') or symbol).lower()
    symbol_lower = symbol.lower()

    if 'gold' in name or 'gc=' in symbol_lower:
        commodity_type = "贵金属-黄金"
        unit = "盎司(oz)"
    elif 'silver' in name or 'si=' in symbol_lower:
        commodity_type = "贵金属-白银"
        unit = "盎司(oz)"
    elif 'oil' in name or 'crude' in name or 'cl=' in symbol_lower:
        commodity_type = "能源-原油"
        unit = "桶(barrel)"
    elif 'gas' in name or 'ng=' in symbol_lower:
        commodity_type = "能源-天然气"
        unit = "百万英热单位(MMBtu)"
    else:
        commodity_type = "其他"
        unit = "单位"

    fundamentals = {
        # 商品特有信息
        "commodity_type": commodity_type,
        "unit": unit,
        "spot_price": info.get('currentPrice') or info.get('regularMarketPrice'),

        # 通用指标
        "ytd_return": info.get('ytdReturn'),
        "average_volume": info.get('averageVolume'),
        "fifty_two_week_high": info.get('fiftyTwoWeekHigh'),
        "fifty_two_week_low": info.get('fiftyTwoWeekLow')
    }

    return {k: v for k, v in fundamentals.items() if v is not None}


def extract_fundamentals(symbol: str, asset_type: AssetType, info: dict, ticker: yf.Ticker) -> Dict[str, Any]:
    """根据资产类型提取基本面信息"""
    if asset_type == AssetType.STOCK:
        return extract_stock_fundamentals(info, ticker)
    elif asset_type == AssetType.ETF:
        return extract_etf_fundamentals(info, ticker)
    elif asset_type == AssetType.INDEX:
        return extract_index_fundamentals(info, ticker)
    elif asset_type == AssetType.COMMODITY:
        return extract_commodity_fundamentals(symbol, info, ticker)
    else:
        return {}


# ==================== API 端点 ====================

@router.get("/assets/{symbol}", response_model=UnifiedAssetResponse)
async def get_unified_asset(
    symbol: str = Path(..., description="资产代码（如AAPL, SPY, ^GSPC, GC=F）")
) -> UnifiedAssetResponse:
    """
    统一资产查询接口

    **功能**：
    - 自动检测资产类型（股票、ETF、指数、大宗商品）
    - 返回完整信息（基础信息 + 基本面数据）
    - 基本面数据以JSON格式返回，不同资产类型字段不同

    **支持的资产类型**：
    - 股票：AAPL, MSFT, 0700.HK
    - ETF：SPY, QQQ, IVV
    - 指数：^GSPC (S&P 500), ^DJI (道琼斯), ^IXIC (纳斯达克)
    - 大宗商品：GC=F (黄金), CL=F (原油), SI=F (白银)

    **返回字段**：
    - asset_type: 资产类型
    - basic: 基础信息（价格、涨跌等）
    - fundamentals: 基本面数据（JSON格式，类型特有）

    **示例**：
    - 查询苹果股票：`/api/v2/assets/AAPL`
    - 查询标普500ETF：`/api/v2/assets/SPY`
    - 查询标普500指数：`/api/v2/assets/^GSPC`
    - 查询黄金期货：`/api/v2/assets/GC=F`
    """
    try:
        logger.info(f"Fetching unified asset info for {symbol}")

        # 创建Ticker对象
        ticker = yf.Ticker(symbol)
        info = ticker.info

        # 检查数据有效性
        if not info or info.get('regularMarketPrice') is None and info.get('currentPrice') is None:
            # 尝试检查是否有历史数据（某些资产可能只有历史数据）
            hist = ticker.history(period="5d")
            if hist.empty:
                raise HTTPException(
                    status_code=404,
                    detail=f"找不到资产: {symbol}"
                )

        # 自动检测资产类型
        asset_type = detect_asset_type(symbol, info)
        logger.info(f"Detected asset type for {symbol}: {asset_type.value}")

        # 提取基础信息
        basic_info = extract_basic_info(symbol, info)

        # 提取基本面信息
        fundamentals = extract_fundamentals(symbol, asset_type, info, ticker)

        logger.info(f"Successfully retrieved unified asset info for {symbol}")

        return UnifiedAssetResponse(
            asset_type=asset_type.value.upper(),
            basic=basic_info,
            fundamentals=fundamentals if fundamentals else None
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get unified asset info for {symbol}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"获取资产信息失败: {str(e)}"
        )


@router.get("/assets/{symbol}/history")
async def get_asset_history(
    symbol: str = Path(..., description="资产代码"),
    interval: str = "1d",
    period: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    """
    获取资产K线历史数据（统一接口）

    此接口重定向到时间序列API，提供统一的访问点。
    详细参数说明请参考 /api/v2/stocks/{symbol}/history
    """
    # 直接导入并调用时间序列服务
    from .timeseries import timeseries_service
    return timeseries_service.get_history(symbol, interval, period, start_date, end_date)
