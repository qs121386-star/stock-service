"""
基础资产模型 - 所有资产类型的父类
遵循面向对象设计：封装、继承、多态
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from enum import Enum


class AssetType(str, Enum):
    """资产类型枚举"""
    STOCK = "stock"
    ETF = "etf"
    INDEX = "index"
    COMMODITY = "commodity"


class BaseAssetInfo(BaseModel):
    """基础资产信息模型 - 所有资产共有的基本字段"""
    symbol: str = Field(..., description="资产代码")
    name: Optional[str] = Field(None, description="资产名称")
    asset_type: AssetType = Field(..., description="资产类型")
    exchange: Optional[str] = Field(None, description="交易所简称")
    exchange_full_name: Optional[str] = Field(None, description="交易所全称")
    currency: Optional[str] = Field(None, description="货币")

    # 价格信息
    current_price: Optional[float] = Field(None, description="当前价格")
    previous_close: Optional[float] = Field(None, description="前收盘价")
    open_price: Optional[float] = Field(None, description="开盘价")
    day_high: Optional[float] = Field(None, description="日最高价")
    day_low: Optional[float] = Field(None, description="日最低价")

    # 涨跌信息
    change_amount: Optional[float] = Field(None, description="涨跌额度")
    change_percent: Optional[float] = Field(None, description="涨跌幅度(%)")

    # 交易信息
    volume: Optional[int] = Field(None, description="成交量")

    class Config:
        use_enum_values = True


class BaseAssetFundamentals(BaseModel):
    """基础资产基本面信息 - 可被子类扩展"""
    symbol: str = Field(..., description="资产代码")
    asset_type: AssetType = Field(..., description="资产类型")

    # 价格范围
    fifty_two_week_high: Optional[float] = Field(None, description="52周最高价")
    fifty_two_week_low: Optional[float] = Field(None, description="52周最低价")
    all_time_high: Optional[float] = Field(None, description="历史最高价")
    all_time_low: Optional[float] = Field(None, description="历史最低价")

    class Config:
        use_enum_values = True


class AssetResponse(BaseModel):
    """资产完整信息响应模型"""
    basic_info: BaseAssetInfo
    fundamentals: Optional[BaseAssetFundamentals] = None
    timestamp: datetime = Field(default_factory=datetime.now, description="查询时间")
