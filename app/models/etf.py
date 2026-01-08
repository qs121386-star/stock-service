"""
ETF (交易所交易基金) 模型
继承自基础资产模型
"""
from typing import Optional
from pydantic import Field
from .base_asset import BaseAssetInfo, BaseAssetFundamentals, AssetType


class ETFInfo(BaseAssetInfo):
    """ETF基本信息 - 继承并扩展基础资产信息"""
    asset_type: AssetType = Field(default=AssetType.ETF, description="资产类型")

    # ETF特有字段
    net_asset_value: Optional[float] = Field(None, description="净资产价值(NAV)")
    total_assets: Optional[float] = Field(None, description="总资产规模")
    ytd_return: Optional[float] = Field(None, description="年初至今回报率(%)")


class ETFFundamentals(BaseAssetFundamentals):
    """ETF基本面信息 - 继承并扩展基础资产基本面"""
    asset_type: AssetType = Field(default=AssetType.ETF, description="资产类型")

    # ETF特有基本面
    category: Optional[str] = Field(None, description="ETF类别")
    expense_ratio: Optional[float] = Field(None, description="费用率(%)")
    inception_date: Optional[str] = Field(None, description="成立日期")
    average_volume: Optional[int] = Field(None, description="平均成交量")
    pe_ratio: Optional[float] = Field(None, description="市盈率")
    beta: Optional[float] = Field(None, description="贝塔系数")
