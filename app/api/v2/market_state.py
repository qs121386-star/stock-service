"""
市场状态 API
提供市场开闭状态查询功能
"""
import logging
from typing import List, Optional
from datetime import datetime, timezone
from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel, Field
import pandas_market_calendars as mcal
import pytz

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v2", tags=["market-state"])


# ==================== 响应模型 ====================

class MarketStateItem(BaseModel):
    """市场状态单项"""
    name: str = Field(..., description="市场名称")
    code: str = Field(..., description="MIC代码")
    country: str = Field(..., description="国家")
    is_market_open: bool = Field(..., description="是否开市")
    time_after_open: Optional[str] = Field(None, description="开市后经过时间（秒）")
    time_to_open: Optional[str] = Field(None, description="距离开市时间（秒）")
    time_to_close: Optional[str] = Field(None, description="距离闭市时间（秒）")

    class Config:
        json_schema_extra = {
            "example": {
                "name": "NYSE",
                "code": "XNYS",
                "country": "United States",
                "is_market_open": True,
                "time_after_open": "3600",
                "time_to_close": "7200"
            }
        }


# ==================== 市场状态服务 ====================

class MarketStateService:
    """市场状态服务"""

    # 市场与交易日历的映射
    MARKET_CALENDARS = {
        "United States": [
            {"name": "NYSE", "code": "XNYS", "calendar": "NYSE"},
            {"name": "NASDAQ", "code": "XNAS", "calendar": "NASDAQ"}
        ],
        "Hong Kong": [
            {"name": "HKEX", "code": "XHKG", "calendar": "HKEX"}
        ],
        "China": [
            {"name": "SSE", "code": "XSHG", "calendar": "SSE"},
            {"name": "SZSE", "code": "XSHE", "calendar": "XSHE"}
        ]
    }

    @staticmethod
    def get_market_state(country: Optional[str] = None) -> List[MarketStateItem]:
        """
        获取市场状态

        Args:
            country: 国家名称（United States, Hong Kong, China）

        Returns:
            市场状态列表
        """
        results = []

        # 确定要查询的国家
        if country:
            countries = [country] if country in MarketStateService.MARKET_CALENDARS else []
        else:
            countries = list(MarketStateService.MARKET_CALENDARS.keys())

        # 获取当前时间（UTC）
        now_utc = datetime.now(timezone.utc)

        # 遍历所有市场
        for country_name in countries:
            markets = MarketStateService.MARKET_CALENDARS.get(country_name, [])

            for market in markets:
                try:
                    state = MarketStateService._get_single_market_state(
                        market["name"],
                        market["code"],
                        market["calendar"],
                        country_name,
                        now_utc
                    )
                    results.append(state)

                except Exception as e:
                    logger.warning(f"Failed to get state for {market['name']}: {e}")
                    # 返回默认状态（闭市）
                    results.append(MarketStateItem(
                        name=market["name"],
                        code=market["code"],
                        country=country_name,
                        is_market_open=False,
                        time_after_open=None,
                        time_to_open=None,
                        time_to_close=None
                    ))

        return results

    @staticmethod
    def _get_single_market_state(
        name: str,
        code: str,
        calendar_name: str,
        country: str,
        now_utc: datetime
    ) -> MarketStateItem:
        """
        获取单个市场的状态

        Args:
            name: 市场名称
            code: MIC代码
            calendar_name: 日历名称
            country: 国家
            now_utc: 当前UTC时间

        Returns:
            市场状态
        """
        # 获取交易日历
        try:
            cal = mcal.get_calendar(calendar_name)
        except Exception as e:
            logger.error(f"Failed to get calendar for {calendar_name}: {e}")
            # 对于无法获取日历的市场，返回闭市状态
            return MarketStateItem(
                name=name,
                code=code,
                country=country,
                is_market_open=False
            )

        # 获取今天的交易时段
        today_str = now_utc.strftime("%Y-%m-%d")
        schedule = cal.schedule(start_date=today_str, end_date=today_str)

        # 检查今天是否为交易日
        if schedule.empty:
            # 非交易日，市场闭市
            return MarketStateItem(
                name=name,
                code=code,
                country=country,
                is_market_open=False,
                time_after_open=None,
                time_to_open=None,
                time_to_close=None
            )

        # 获取开市和闭市时间
        market_open = schedule.iloc[0]['market_open']
        market_close = schedule.iloc[0]['market_close']

        # 转换为UTC时间（如果不是UTC）
        if market_open.tzinfo is None:
            market_open = market_open.tz_localize(cal.tz)
        market_open_utc = market_open.astimezone(timezone.utc)

        if market_close.tzinfo is None:
            market_close = market_close.tz_localize(cal.tz)
        market_close_utc = market_close.astimezone(timezone.utc)

        # 判断市场状态
        is_open = market_open_utc <= now_utc < market_close_utc

        # 计算时间差（秒）
        if is_open:
            # 市场开市中
            time_after_open = int((now_utc - market_open_utc).total_seconds())
            time_to_close = int((market_close_utc - now_utc).total_seconds())

            return MarketStateItem(
                name=name,
                code=code,
                country=country,
                is_market_open=True,
                time_after_open=str(time_after_open),
                time_to_open=None,
                time_to_close=str(time_to_close)
            )
        elif now_utc < market_open_utc:
            # 尚未开市
            time_to_open = int((market_open_utc - now_utc).total_seconds())

            return MarketStateItem(
                name=name,
                code=code,
                country=country,
                is_market_open=False,
                time_after_open=None,
                time_to_open=str(time_to_open),
                time_to_close=None
            )
        else:
            # 已经闭市
            return MarketStateItem(
                name=name,
                code=code,
                country=country,
                is_market_open=False,
                time_after_open=None,
                time_to_open=None,
                time_to_close=None
            )


# 服务实例
market_state_service = MarketStateService()


# ==================== API 端点 ====================

@router.get("/market-state", response_model=List[MarketStateItem])
async def get_market_state(
    country: Optional[str] = Query(None, description="国家名称（United States, Hong Kong, China）")
) -> List[MarketStateItem]:
    """
    获取市场开闭状态

    **功能**：
    - 基于交易日历判断市场是否开市
    - 自动处理节假日和特殊交易日
    - 计算距开盘/闭市的时间

    **支持的市场**：
    - **United States**: NYSE (XNYS), NASDAQ (XNAS)
    - **Hong Kong**: HKEX (XHKG)
    - **China**: SSE (XSHG), SZSE (XSHE)

    **数据来源**：
    - pandas-market-calendars库（包含官方交易日历）

    **示例**：
    - 获取所有市场状态：`/api/v2/market-state`
    - 获取美股市场状态：`/api/v2/market-state?country=United States`
    - 获取港股市场状态：`/api/v2/market-state?country=Hong Kong`
    """
    try:
        logger.info(f"Fetching market state for country: {country or 'ALL'}")
        results = market_state_service.get_market_state(country)

        if not results:
            raise HTTPException(
                status_code=404,
                detail=f"No market data found for country: {country}"
            )

        return results

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get market state: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"获取市场状态失败: {str(e)}"
        )
