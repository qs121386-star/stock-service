"""
K线数据 API
提供历史价格数据（日K线和分钟K线）
"""
import logging
from typing import Optional, List
from datetime import datetime, timedelta
from fastapi import APIRouter, Path, Query, HTTPException
from pydantic import BaseModel, Field
import yfinance as yf
import pandas as pd

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v2", tags=["timeseries"])


# ==================== 响应模型 ====================

class KlineValue(BaseModel):
    """K线数据点"""
    datetime: str = Field(..., description="时间（日期或日期时间）")
    open: str = Field(..., description="开盘价")
    high: str = Field(..., description="最高价")
    low: str = Field(..., description="最低价")
    close: str = Field(..., description="收盘价")
    volume: str = Field(..., description="成交量")

    class Config:
        json_schema_extra = {
            "example": {
                "datetime": "2026-01-09",
                "open": "150.00",
                "high": "152.00",
                "low": "149.50",
                "close": "151.00",
                "volume": "50000000"
            }
        }


class TimeSeriesMeta(BaseModel):
    """时间序列元数据"""
    symbol: str = Field(..., description="资产代码")
    interval: str = Field(..., description="时间间隔")
    currency: str = Field(default="USD", description="货币")
    exchange: str = Field(default="", description="交易所")
    type: str = Field(default="Common Stock", description="资产类型")

    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "AAPL",
                "interval": "1d",
                "currency": "USD",
                "exchange": "NMS",
                "type": "Common Stock"
            }
        }


class TimeSeriesResponse(BaseModel):
    """时间序列响应"""
    meta: TimeSeriesMeta = Field(..., description="元数据")
    values: List[KlineValue] = Field(..., description="K线数据列表")

    class Config:
        json_schema_extra = {
            "example": {
                "meta": {
                    "symbol": "AAPL",
                    "interval": "1d",
                    "currency": "USD",
                    "exchange": "NMS"
                },
                "values": [
                    {
                        "datetime": "2026-01-09",
                        "open": "150.00",
                        "high": "152.00",
                        "low": "149.50",
                        "close": "151.00",
                        "volume": "50000000"
                    }
                ]
            }
        }


# ==================== K线数据服务 ====================

class TimeSeriesService:
    """K线数据服务"""

    VALID_INTERVALS = ["1m", "2m", "5m", "15m", "30m", "60m", "90m", "1h", "1d", "5d", "1wk", "1mo", "3mo"]
    VALID_PERIODS = ["1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max"]

    @staticmethod
    def get_history(
        symbol: str,
        interval: str = "1d",
        period: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> TimeSeriesResponse:
        """
        获取K线历史数据

        Args:
            symbol: 资产代码
            interval: 时间间隔（1m, 5m, 1h, 1d等）
            period: 时间周期（1d, 1mo, 1y等）
            start_date: 开始日期（YYYY-MM-DD）
            end_date: 结束日期（YYYY-MM-DD）

        Returns:
            时间序列响应

        Raises:
            HTTPException: 数据获取失败
        """
        try:
            # 验证interval
            if interval not in TimeSeriesService.VALID_INTERVALS:
                raise ValueError(f"Invalid interval: {interval}. Valid: {TimeSeriesService.VALID_INTERVALS}")

            # 验证period（如果提供）
            if period and period not in TimeSeriesService.VALID_PERIODS:
                raise ValueError(f"Invalid period: {period}. Valid: {TimeSeriesService.VALID_PERIODS}")

            logger.info(f"Fetching history for {symbol}: interval={interval}, period={period}, "
                       f"start={start_date}, end={end_date}")

            # 创建Ticker对象
            ticker = yf.Ticker(symbol)

            # 获取历史数据
            if start_date and end_date:
                # 使用日期范围
                df = ticker.history(interval=interval, start=start_date, end=end_date)
            else:
                # 使用period（默认1个月）
                period = period or "1mo"
                df = ticker.history(interval=interval, period=period)

            # 检查数据
            if df.empty:
                raise ValueError(f"No data found for symbol {symbol}")

            # 获取资产信息（用于元数据）
            info = ticker.info
            currency = info.get("currency", "USD")
            exchange = info.get("exchange", "")
            asset_type = info.get("quoteType", "Common Stock")

            # 转换DataFrame为响应格式
            values = []
            for index, row in df.iterrows():
                # 处理时间格式
                if isinstance(index, pd.Timestamp):
                    # 根据interval决定时间格式
                    if interval in ["1d", "5d", "1wk", "1mo", "3mo"]:
                        datetime_str = index.strftime("%Y-%m-%d")
                    else:
                        datetime_str = index.strftime("%Y-%m-%d %H:%M:%S")
                else:
                    datetime_str = str(index)

                values.append(KlineValue(
                    datetime=datetime_str,
                    open=f"{row['Open']:.2f}" if pd.notna(row['Open']) else "0",
                    high=f"{row['High']:.2f}" if pd.notna(row['High']) else "0",
                    low=f"{row['Low']:.2f}" if pd.notna(row['Low']) else "0",
                    close=f"{row['Close']:.2f}" if pd.notna(row['Close']) else "0",
                    volume=str(int(row['Volume'])) if pd.notna(row['Volume']) else "0"
                ))

            # 构造响应
            response = TimeSeriesResponse(
                meta=TimeSeriesMeta(
                    symbol=symbol,
                    interval=interval,
                    currency=currency,
                    exchange=exchange,
                    type=asset_type
                ),
                values=values
            )

            logger.info(f"Successfully fetched {len(values)} data points for {symbol}")
            return response

        except Exception as e:
            logger.error(f"Failed to fetch history for {symbol}: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"获取K线数据失败: {str(e)}"
            )


# 服务实例
timeseries_service = TimeSeriesService()


# ==================== API 端点 ====================

@router.get("/stocks/{symbol}/history", response_model=TimeSeriesResponse)
async def get_stock_history(
    symbol: str = Path(..., description="股票代码（如AAPL, 0700.HK）"),
    interval: str = Query("1d", description="时间间隔：1m,5m,15m,1h,1d,1wk,1mo等"),
    period: Optional[str] = Query(None, description="时间周期：1d,1mo,1y,max等（与日期范围二选一）"),
    start_date: Optional[str] = Query(None, description="开始日期（YYYY-MM-DD）"),
    end_date: Optional[str] = Query(None, description="结束日期（YYYY-MM-DD）")
) -> TimeSeriesResponse:
    """
    获取股票K线历史数据

    **功能**：
    - 支持多种时间间隔（分钟、小时、日、周、月）
    - 支持period或日期范围查询
    - 返回OHLCV数据

    **时间间隔**：
    - 分钟级：1m, 2m, 5m, 15m, 30m, 60m, 90m, 1h
    - 日级及以上：1d, 5d, 1wk, 1mo, 3mo

    **数据限制**（yfinance限制）：
    - 1分钟数据：仅最近7天
    - 分钟级数据：仅最近60天
    - 日线及以上：可获取全部历史

    **示例**：
    - 获取最近1个月日K线：`/api/v2/stocks/AAPL/history?interval=1d&period=1mo`
    - 获取最近5天的5分钟K线：`/api/v2/stocks/AAPL/history?interval=5m&period=5d`
    - 获取指定日期范围：`/api/v2/stocks/AAPL/history?interval=1d&start_date=2025-01-01&end_date=2026-01-10`
    """
    return timeseries_service.get_history(symbol, interval, period, start_date, end_date)


@router.get("/etfs/{symbol}/history", response_model=TimeSeriesResponse)
async def get_etf_history(
    symbol: str = Path(..., description="ETF代码（如SPY, QQQ）"),
    interval: str = Query("1d", description="时间间隔"),
    period: Optional[str] = Query(None, description="时间周期"),
    start_date: Optional[str] = Query(None, description="开始日期（YYYY-MM-DD）"),
    end_date: Optional[str] = Query(None, description="结束日期（YYYY-MM-DD）")
) -> TimeSeriesResponse:
    """获取ETF K线历史数据（同股票接口）"""
    return timeseries_service.get_history(symbol, interval, period, start_date, end_date)


@router.get("/indices/{symbol}/history", response_model=TimeSeriesResponse)
async def get_index_history(
    symbol: str = Path(..., description="指数代码（如^GSPC, ^IXIC）"),
    interval: str = Query("1d", description="时间间隔"),
    period: Optional[str] = Query(None, description="时间周期"),
    start_date: Optional[str] = Query(None, description="开始日期（YYYY-MM-DD）"),
    end_date: Optional[str] = Query(None, description="结束日期（YYYY-MM-DD）")
) -> TimeSeriesResponse:
    """获取指数K线历史数据（同股票接口）"""
    return timeseries_service.get_history(symbol, interval, period, start_date, end_date)


@router.get("/commodities/{symbol}/history", response_model=TimeSeriesResponse)
async def get_commodity_history(
    symbol: str = Path(..., description="商品代码（如GC=F, CL=F）"),
    interval: str = Query("1d", description="时间间隔"),
    period: Optional[str] = Query(None, description="时间周期"),
    start_date: Optional[str] = Query(None, description="开始日期（YYYY-MM-DD）"),
    end_date: Optional[str] = Query(None, description="结束日期（YYYY-MM-DD）")
) -> TimeSeriesResponse:
    """获取商品期货K线历史数据（同股票接口）"""
    return timeseries_service.get_history(symbol, interval, period, start_date, end_date)
