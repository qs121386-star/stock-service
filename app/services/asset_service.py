"""
资产服务类
使用统一的资产提供者处理不同类型资产
体现面向对象的多态思想
"""
import logging
from typing import Union
from ..models.base_asset import AssetType, AssetResponse
from ..models.stock import StockInfoV2, StockFundamentalsV2
from ..models.etf import ETFInfo, ETFFundamentals
from ..models.index import IndexInfo, IndexFundamentals
from ..models.commodity import CommodityInfo, CommodityFundamentals
from ..providers.unified_asset_provider import UnifiedAssetProvider


logger = logging.getLogger(__name__)


class AssetService:
    """
    资产服务类
    提供统一的资产查询接口，使用多态处理不同资产类型
    """

    def __init__(self, provider: UnifiedAssetProvider):
        """
        初始化资产服务

        Args:
            provider: 统一资产数据提供者
        """
        self.provider = provider
        logger.info("AssetService initialized")

    def get_asset_basic_info(
        self,
        symbol: str,
        asset_type: AssetType
    ) -> Union[StockInfoV2, ETFInfo, IndexInfo, CommodityInfo]:
        """
        获取资产基本信息

        Args:
            symbol: 资产代码
            asset_type: 资产类型

        Returns:
            对应资产类型的基本信息
        """
        logger.info(f"Fetching basic info for {symbol} ({asset_type})")
        return self.provider.get_asset_info(symbol, asset_type)

    def get_asset_fundamentals(
        self,
        symbol: str,
        asset_type: AssetType
    ) -> Union[StockFundamentalsV2, ETFFundamentals, IndexFundamentals, CommodityFundamentals]:
        """
        获取资产基本面信息

        Args:
            symbol: 资产代码
            asset_type: 资产类型

        Returns:
            对应资产类型的基本面信息
        """
        logger.info(f"Fetching fundamentals for {symbol} ({asset_type})")
        return self.provider.get_asset_fundamentals(symbol, asset_type)

    def get_complete_asset_data(
        self,
        symbol: str,
        asset_type: AssetType
    ) -> AssetResponse:
        """
        获取资产完整信息（基本信息+基本面）

        Args:
            symbol: 资产代码
            asset_type: 资产类型

        Returns:
            完整的资产信息响应
        """
        logger.info(f"Fetching complete data for {symbol} ({asset_type})")

        try:
            basic_info = self.get_asset_basic_info(symbol, asset_type)
            fundamentals = self.get_asset_fundamentals(symbol, asset_type)

            return AssetResponse(
                basic_info=basic_info,
                fundamentals=fundamentals
            )
        except Exception as e:
            logger.error(f"Error getting complete data for {symbol}: {str(e)}")
            raise

    def clear_cache(self) -> None:
        """清空缓存"""
        self.provider.clear_cache()
        logger.info("Service cache cleared")
