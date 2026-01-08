"""
股票服务层
封装业务逻辑，使用依赖注入模式，体现面向对象的封装和单一职责原则
"""
import logging
from typing import Optional, Dict, Any
from datetime import datetime
from ..models.stock import StockInfo, CompanyFundamentals, StockResponse
from ..providers.base import BaseStockProvider


logger = logging.getLogger(__name__)


class StockService:
    """
    股票服务类

    负责协调业务逻辑，通过依赖注入的方式使用数据提供者
    体现了面向对象的封装和依赖倒置原则
    """

    def __init__(self, provider: BaseStockProvider):
        """
        初始化股票服务

        Args:
            provider: 股票数据提供者（可以是任何BaseStockProvider的实现）
                     体现多态：接收抽象类型，具体类型由调用者决定
        """
        self._provider = provider
        logger.info(f"StockService initialized with provider: {provider.__class__.__name__}")

    def get_stock_basic_info(self, symbol: str) -> StockInfo:
        """
        获取股票基本信息

        体现封装：对外提供简洁的接口，内部处理细节对调用者透明

        Args:
            symbol: 股票代码

        Returns:
            StockInfo: 股票基本信息

        Raises:
            ValueError: 当股票代码无效时
            Exception: 当获取数据失败时
        """
        logger.info(f"Getting basic info for stock: {symbol}")

        # 验证和规范化股票代码
        normalized_symbol = self._normalize_symbol(symbol)

        # 委托给数据提供者（体现多态）
        return self._provider.get_stock_info(normalized_symbol)

    def get_company_fundamentals(self, symbol: str) -> CompanyFundamentals:
        """
        获取公司基本面信息

        体现封装：业务逻辑与数据获取逻辑分离

        Args:
            symbol: 股票代码

        Returns:
            CompanyFundamentals: 公司基本面信息

        Raises:
            ValueError: 当股票代码无效时
            Exception: 当获取数据失败时
        """
        logger.info(f"Getting fundamentals for stock: {symbol}")

        # 验证和规范化股票代码
        normalized_symbol = self._normalize_symbol(symbol)

        # 委托给数据提供者
        return self._provider.get_company_fundamentals(normalized_symbol)

    def get_complete_stock_data(self, symbol: str) -> StockResponse:
        """
        获取完整的股票数据（基本信息+基本面）

        这是一个组合方法，展示了业务逻辑的封装

        Args:
            symbol: 股票代码

        Returns:
            StockResponse: 包含完整股票信息的响应对象

        Raises:
            ValueError: 当股票代码无效时
            Exception: 当获取数据失败时
        """
        logger.info(f"Getting complete stock data for: {symbol}")

        try:
            # 验证和规范化股票代码
            normalized_symbol = self._normalize_symbol(symbol)

            # 获取基本信息
            basic_info = self._provider.get_stock_info(normalized_symbol)

            # 获取基本面信息（如果失败不影响基本信息的返回）
            fundamentals = None
            try:
                fundamentals = self._provider.get_company_fundamentals(normalized_symbol)
            except Exception as e:
                logger.warning(f"Failed to get fundamentals for {symbol}: {str(e)}")

            # 构造响应对象
            response = StockResponse(
                basic_info=basic_info,
                fundamentals=fundamentals,
                timestamp=datetime.now()
            )

            logger.info(f"Successfully retrieved complete data for {symbol}")
            return response

        except Exception as e:
            logger.error(f"Error getting complete stock data for {symbol}: {str(e)}")
            raise

    def validate_stock_symbol(self, symbol: str) -> bool:
        """
        验证股票代码是否有效

        Args:
            symbol: 股票代码

        Returns:
            bool: 股票代码是否有效
        """
        try:
            normalized_symbol = self._normalize_symbol(symbol)
            return self._provider.validate_symbol(normalized_symbol)
        except Exception as e:
            logger.error(f"Error validating symbol {symbol}: {str(e)}")
            return False

    def compare_stocks(self, symbols: list[str]) -> Dict[str, Any]:
        """
        比较多个股票的基本信息

        展示了更复杂的业务逻辑封装

        Args:
            symbols: 股票代码列表

        Returns:
            Dict: 包含各股票对比信息的字典
        """
        logger.info(f"Comparing stocks: {symbols}")

        comparison_data = {}
        for symbol in symbols:
            try:
                normalized_symbol = self._normalize_symbol(symbol)
                stock_info = self._provider.get_stock_info(normalized_symbol)
                comparison_data[normalized_symbol] = stock_info
            except Exception as e:
                logger.warning(f"Failed to get data for {symbol}: {str(e)}")
                comparison_data[symbol] = None

        return comparison_data

    def _normalize_symbol(self, symbol: str) -> str:
        """
        规范化股票代码

        私有方法，体现封装：内部实现细节对外隐藏

        Args:
            symbol: 原始股票代码

        Returns:
            str: 规范化后的股票代码

        Raises:
            ValueError: 当股票代码为空或无效时
        """
        if not symbol or not isinstance(symbol, str):
            raise ValueError("Stock symbol must be a non-empty string")

        # 转换为大写并去除空格
        normalized = symbol.strip().upper()

        if not normalized:
            raise ValueError("Stock symbol cannot be empty")

        return normalized

    @property
    def provider(self) -> BaseStockProvider:
        """
        获取当前使用的数据提供者

        使用属性装饰器，体现封装：提供只读访问

        Returns:
            BaseStockProvider: 当前的数据提供者
        """
        return self._provider

    def set_provider(self, provider: BaseStockProvider) -> None:
        """
        动态切换数据提供者

        体现多态：可以在运行时切换不同的提供者实现

        Args:
            provider: 新的数据提供者
        """
        if not isinstance(provider, BaseStockProvider):
            raise TypeError("Provider must be an instance of BaseStockProvider")

        old_provider = self._provider.__class__.__name__
        self._provider = provider
        logger.info(f"Provider changed from {old_provider} to {provider.__class__.__name__}")
