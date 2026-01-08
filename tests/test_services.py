"""
测试服务层

展示如何测试业务逻辑层
"""
import pytest
from unittest.mock import Mock, MagicMock
from app.services.stock_service import StockService
from app.models.stock import StockInfo, CompanyFundamentals
from app.providers.base import BaseStockProvider


class MockProvider(BaseStockProvider):
    """模拟数据提供者，用于测试"""

    def _initialize(self):
        pass

    def validate_symbol(self, symbol: str) -> bool:
        return symbol == "AAPL"

    def get_stock_info(self, symbol: str) -> StockInfo:
        if symbol != "AAPL":
            raise ValueError("Invalid symbol")
        return StockInfo(
            symbol="AAPL",
            name="Apple Inc.",
            current_price=150.0,
            previous_close=149.0
        )

    def get_company_fundamentals(self, symbol: str) -> CompanyFundamentals:
        if symbol != "AAPL":
            raise ValueError("Invalid symbol")
        return CompanyFundamentals(
            symbol="AAPL",
            company_name="Apple Inc.",
            pe_ratio=25.0
        )


class TestStockService:
    """StockService测试类"""

    @pytest.fixture
    def service(self):
        """创建service实例的fixture"""
        provider = MockProvider()
        return StockService(provider)

    def test_get_stock_basic_info(self, service):
        """测试获取股票基本信息"""
        stock_info = service.get_stock_basic_info("AAPL")

        assert isinstance(stock_info, StockInfo)
        assert stock_info.symbol == "AAPL"
        assert stock_info.name == "Apple Inc."

    def test_get_company_fundamentals(self, service):
        """测试获取公司基本面信息"""
        fundamentals = service.get_company_fundamentals("AAPL")

        assert isinstance(fundamentals, CompanyFundamentals)
        assert fundamentals.symbol == "AAPL"
        assert fundamentals.company_name == "Apple Inc."

    def test_validate_stock_symbol_valid(self, service):
        """测试验证有效股票代码"""
        assert service.validate_stock_symbol("AAPL") == True

    def test_validate_stock_symbol_invalid(self, service):
        """测试验证无效股票代码"""
        assert service.validate_stock_symbol("INVALID") == False

    def test_normalize_symbol(self, service):
        """测试股票代码规范化"""
        assert service._normalize_symbol("  aapl  ") == "AAPL"
        assert service._normalize_symbol("msft") == "MSFT"

    def test_normalize_symbol_empty(self, service):
        """测试空股票代码规范化"""
        with pytest.raises(ValueError):
            service._normalize_symbol("")

    def test_set_provider(self, service):
        """测试动态切换数据提供者（多态）"""
        new_provider = MockProvider()
        service.set_provider(new_provider)

        assert service.provider == new_provider

    def test_compare_stocks(self, service):
        """测试股票对比功能"""
        symbols = ["AAPL", "INVALID"]
        comparison = service.compare_stocks(symbols)

        assert "AAPL" in comparison
        assert "INVALID" in comparison
        assert comparison["AAPL"] is not None
        assert comparison["INVALID"] is None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
