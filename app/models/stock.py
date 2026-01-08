"""
股票数据模型
定义股票基本信息和基本面信息的数据结构
支持面向对象的继承结构
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from .base_asset import BaseAssetInfo, BaseAssetFundamentals, AssetType


class StockInfo(BaseModel):
    """股票基本信息模型"""
    symbol: str = Field(..., description="股票代码")
    name: Optional[str] = Field(None, description="股票名称")
    exchange: Optional[str] = Field(None, description="交易所简称")
    exchange_full_name: Optional[str] = Field(None, description="交易所全称")
    currency: Optional[str] = Field(None, description="货币")
    current_price: Optional[float] = Field(None, description="当前价格")
    previous_close: Optional[float] = Field(None, description="前收盘价")
    open_price: Optional[float] = Field(None, description="开盘价")
    day_high: Optional[float] = Field(None, description="日最高价")
    day_low: Optional[float] = Field(None, description="日最低价")
    volume: Optional[int] = Field(None, description="成交量")
    market_cap: Optional[float] = Field(None, description="市值")
    change_amount: Optional[float] = Field(None, description="涨跌额度")
    change_percent: Optional[float] = Field(None, description="涨跌幅度(%)")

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
                "market_cap": 2500000000000,
                "change_amount": 0.45,
                "change_percent": 0.30
            }
        }


class CompanyFundamentals(BaseModel):
    """公司基本面信息模型"""
    symbol: str = Field(..., description="股票代码")
    company_name: Optional[str] = Field(None, description="公司名称")
    sector: Optional[str] = Field(None, description="所属板块")
    industry: Optional[str] = Field(None, description="所属行业")

    # 估值指标
    pe_ratio: Optional[float] = Field(None, description="市盈率 (P/E) - 后续")
    forward_pe: Optional[float] = Field(None, description="前瞻市盈率 (Forward P/E)")
    pb_ratio: Optional[float] = Field(None, description="市净率 (P/B)")
    ps_ratio: Optional[float] = Field(None, description="市销率 (P/S)")
    peg_ratio: Optional[float] = Field(None, description="PEG比率")

    # 盈利能力指标
    profit_margin: Optional[float] = Field(None, description="利润率")
    operating_margin: Optional[float] = Field(None, description="营业利润率")
    return_on_assets: Optional[float] = Field(None, description="资产回报率 (ROA)")
    return_on_equity: Optional[float] = Field(None, description="股本回报率 (ROE)")

    # 财务健康指标
    total_revenue: Optional[float] = Field(None, description="总收入")
    revenue_per_share: Optional[float] = Field(None, description="每股收入")
    earnings_per_share: Optional[float] = Field(None, description="每股收益 (EPS)")
    total_debt: Optional[float] = Field(None, description="总债务")
    total_cash: Optional[float] = Field(None, description="总现金")
    debt_to_equity: Optional[float] = Field(None, description="债务股本比")
    current_ratio: Optional[float] = Field(None, description="流动比率")

    # 股息信息
    dividend_rate: Optional[float] = Field(None, description="股息率")
    dividend_yield: Optional[float] = Field(None, description="股息收益率")
    payout_ratio: Optional[float] = Field(None, description="派息比率")

    # 其他信息
    book_value: Optional[float] = Field(None, description="账面价值")
    price_to_book: Optional[float] = Field(None, description="市净率")
    beta: Optional[float] = Field(None, description="贝塔系数")
    fifty_two_week_high: Optional[float] = Field(None, description="52周最高价")
    fifty_two_week_low: Optional[float] = Field(None, description="52周最低价")
    all_time_high: Optional[float] = Field(None, description="历史最高价")
    all_time_low: Optional[float] = Field(None, description="历史最低价")

    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "AAPL",
                "company_name": "Apple Inc.",
                "sector": "Technology",
                "industry": "Consumer Electronics",
                "pe_ratio": 25.5,
                "pb_ratio": 35.2,
                "profit_margin": 0.25,
                "return_on_equity": 0.45,
                "earnings_per_share": 6.15,
                "dividend_yield": 0.005,
                "beta": 1.2
            }
        }


class StockResponse(BaseModel):
    """股票完整信息响应模型"""
    basic_info: StockInfo
    fundamentals: Optional[CompanyFundamentals] = None
    timestamp: datetime = Field(default_factory=datetime.now, description="查询时间")

    class Config:
        json_schema_extra = {
            "example": {
                "basic_info": {
                    "symbol": "AAPL",
                    "name": "Apple Inc.",
                    "current_price": 150.25
                },
                "fundamentals": {
                    "symbol": "AAPL",
                    "pe_ratio": 25.5,
                    "earnings_per_share": 6.15
                },
                "timestamp": "2024-01-01T12:00:00"
            }
        }


# ==================== 新架构：基于继承的股票模型 ====================

class StockInfoV2(BaseAssetInfo):
    """股票基本信息V2 - 继承并扩展基础资产信息"""
    asset_type: AssetType = Field(default=AssetType.STOCK, description="资产类型")

    # 股票特有字段
    market_cap: Optional[float] = Field(None, description="市值")


class StockFundamentalsV2(BaseAssetFundamentals):
    """股票基本面信息V2 - 继承并扩展基础资产基本面"""
    asset_type: AssetType = Field(default=AssetType.STOCK, description="资产类型")

    # 公司信息
    company_name: Optional[str] = Field(None, description="公司名称")
    sector: Optional[str] = Field(None, description="所属板块")
    industry: Optional[str] = Field(None, description="所属行业")

    # 估值指标
    pe_ratio: Optional[float] = Field(None, description="市盈率 (P/E) - 后续")
    forward_pe: Optional[float] = Field(None, description="前瞻市盈率 (Forward P/E)")
    pb_ratio: Optional[float] = Field(None, description="市净率 (P/B)")
    ps_ratio: Optional[float] = Field(None, description="市销率 (P/S)")
    peg_ratio: Optional[float] = Field(None, description="PEG比率")

    # 盈利能力指标
    profit_margin: Optional[float] = Field(None, description="利润率")
    operating_margin: Optional[float] = Field(None, description="营业利润率")
    return_on_assets: Optional[float] = Field(None, description="资产回报率 (ROA)")
    return_on_equity: Optional[float] = Field(None, description="股本回报率 (ROE)")

    # 财务健康指标
    total_revenue: Optional[float] = Field(None, description="总收入")
    revenue_per_share: Optional[float] = Field(None, description="每股收入")
    earnings_per_share: Optional[float] = Field(None, description="每股收益 (EPS)")
    total_debt: Optional[float] = Field(None, description="总债务")
    total_cash: Optional[float] = Field(None, description="总现金")
    debt_to_equity: Optional[float] = Field(None, description="债务股本比")
    current_ratio: Optional[float] = Field(None, description="流动比率")

    # 股息信息
    dividend_rate: Optional[float] = Field(None, description="股息率")
    dividend_yield: Optional[float] = Field(None, description="股息收益率")
    payout_ratio: Optional[float] = Field(None, description="派息比率")

    # 其他信息
    book_value: Optional[float] = Field(None, description="账面价值")
    price_to_book: Optional[float] = Field(None, description="市净率")
    beta: Optional[float] = Field(None, description="贝塔系数")
