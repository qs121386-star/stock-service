"""
大宗商品模型 (如黄金、白银、铂金、原油等)
继承自基础资产模型
"""
from typing import Optional
from pydantic import Field
from .base_asset import BaseAssetInfo, BaseAssetFundamentals, AssetType


class CommodityInfo(BaseAssetInfo):
    """大宗商品基本信息 - 继承并扩展基础资产信息"""
    asset_type: AssetType = Field(default=AssetType.COMMODITY, description="资产类型")

    # 商品特有字段
    commodity_type: Optional[str] = Field(None, description="商品类型(如:贵金属、能源、农产品)")
    unit: Optional[str] = Field(None, description="计量单位(如:盎司、桶、吨)")
    spot_price: Optional[float] = Field(None, description="现货价格")


class CommodityFundamentals(BaseAssetFundamentals):
    """大宗商品基本面信息 - 继承并扩展基础资产基本面"""
    asset_type: AssetType = Field(default=AssetType.COMMODITY, description="资产类型")

    # 商品特有基本面
    ytd_return: Optional[float] = Field(None, description="年初至今回报率(%)")
    one_month_return: Optional[float] = Field(None, description="1个月回报率(%)")
    three_month_return: Optional[float] = Field(None, description="3个月回报率(%)")
    one_year_return: Optional[float] = Field(None, description="1年回报率(%)")
    volatility: Optional[float] = Field(None, description="波动率(%)")
    average_volume: Optional[int] = Field(None, description="平均成交量")
