"""
市场指数模型 (如标普500、纳斯达克、恒生指数等)
继承自基础资产模型
"""
from typing import Optional
from pydantic import Field
from .base_asset import BaseAssetInfo, BaseAssetFundamentals, AssetType


class IndexInfo(BaseAssetInfo):
    """指数基本信息 - 继承并扩展基础资产信息"""
    asset_type: AssetType = Field(default=AssetType.INDEX, description="资产类型")

    # 指数特有字段
    index_value: Optional[float] = Field(None, description="指数点位")
    ytd_return: Optional[float] = Field(None, description="年初至今回报率(%)")
    market_status: Optional[str] = Field(None, description="市场状态")


class IndexFundamentals(BaseAssetFundamentals):
    """指数基本面信息 - 继承并扩展基础资产基本面"""
    asset_type: AssetType = Field(default=AssetType.INDEX, description="资产类型")

    # 指数特有基本面
    components_count: Optional[int] = Field(None, description="成分股数量")
    market_cap: Optional[float] = Field(None, description="总市值")
    average_pe: Optional[float] = Field(None, description="平均市盈率")
    average_dividend_yield: Optional[float] = Field(None, description="平均股息收益率(%)")
    one_month_return: Optional[float] = Field(None, description="1个月回报率(%)")
    three_month_return: Optional[float] = Field(None, description="3个月回报率(%)")
    one_year_return: Optional[float] = Field(None, description="1年回报率(%)")
    three_year_return: Optional[float] = Field(None, description="3年回报率(%)")
