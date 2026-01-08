"""
股票数据提供者抽象基类
定义了获取股票数据的接口规范，体现面向对象的抽象和封装
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from ..models.stock import StockInfo, CompanyFundamentals


class BaseStockProvider(ABC):
    """
    股票数据提供者抽象基类

    所有具体的数据提供者都必须继承此类并实现其抽象方法
    这体现了面向对象的继承和多态特性
    """

    def __init__(self, config: Optional[Dict[str, Any]] = None):
        """
        初始化数据提供者

        Args:
            config: 配置参数字典
        """
        self.config = config or {}
        self._initialize()

    @abstractmethod
    def _initialize(self) -> None:
        """
        初始化方法，由子类实现具体的初始化逻辑
        体现封装：将初始化细节隐藏在子类中
        """
        pass

    @abstractmethod
    def get_stock_info(self, symbol: str) -> StockInfo:
        """
        获取股票基本信息

        Args:
            symbol: 股票代码

        Returns:
            StockInfo: 股票基本信息对象

        Raises:
            ValueError: 当股票代码无效时
            Exception: 当获取数据失败时
        """
        pass

    @abstractmethod
    def get_company_fundamentals(self, symbol: str) -> CompanyFundamentals:
        """
        获取公司基本面信息

        Args:
            symbol: 股票代码

        Returns:
            CompanyFundamentals: 公司基本面信息对象

        Raises:
            ValueError: 当股票代码无效时
            Exception: 当获取数据失败时
        """
        pass

    @abstractmethod
    def validate_symbol(self, symbol: str) -> bool:
        """
        验证股票代码是否有效

        Args:
            symbol: 股票代码

        Returns:
            bool: 股票代码是否有效
        """
        pass

    def get_full_stock_data(self, symbol: str) -> Dict[str, Any]:
        """
        获取完整的股票数据（基本信息+基本面）

        这是一个模板方法，定义了获取完整数据的流程
        体现了封装：将业务流程封装在基类中

        Args:
            symbol: 股票代码

        Returns:
            Dict: 包含基本信息和基本面的字典

        Raises:
            ValueError: 当股票代码无效时
            Exception: 当获取数据失败时
        """
        # 验证股票代码
        if not self.validate_symbol(symbol):
            raise ValueError(f"Invalid stock symbol: {symbol}")

        # 获取基本信息和基本面（多态：具体实现由子类决定）
        stock_info = self.get_stock_info(symbol)
        fundamentals = self.get_company_fundamentals(symbol)

        return {
            "basic_info": stock_info,
            "fundamentals": fundamentals
        }
