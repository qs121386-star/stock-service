"""
测试数据提供者

展示如何测试面向对象的代码
"""
import pytest
from app.providers.yfinance_provider import YFinanceProvider
from app.models.stock import StockInfo, CompanyFundamentals


class TestYFinanceProvider:
    """YFinanceProvider测试类"""

    @pytest.fixture
    def provider(self):
        """创建provider实例的fixture"""
        return YFinanceProvider()

    def test_validate_symbol_valid(self, provider):
        """测试有效股票代码验证"""
        assert provider.validate_symbol("AAPL") == True

    def test_validate_symbol_invalid(self, provider):
        """测试无效股票代码验证"""
        assert provider.validate_symbol("INVALID123456") == False

    def test_validate_symbol_empty(self, provider):
        """测试空股票代码验证"""
        assert provider.validate_symbol("") == False

    def test_get_stock_info(self, provider):
        """测试获取股票基本信息"""
        stock_info = provider.get_stock_info("AAPL")

        # 验证返回类型
        assert isinstance(stock_info, StockInfo)

        # 验证必需字段
        assert stock_info.symbol == "AAPL"
        assert stock_info.name is not None
        assert stock_info.current_price is not None

    def test_get_company_fundamentals(self, provider):
        """测试获取公司基本面信息"""
        fundamentals = provider.get_company_fundamentals("AAPL")

        # 验证返回类型
        assert isinstance(fundamentals, CompanyFundamentals)

        # 验证必需字段
        assert fundamentals.symbol == "AAPL"
        assert fundamentals.company_name is not None

    def test_get_full_stock_data(self, provider):
        """测试获取完整股票数据（模板方法）"""
        data = provider.get_full_stock_data("AAPL")

        # 验证返回结构
        assert "basic_info" in data
        assert "fundamentals" in data
        assert isinstance(data["basic_info"], StockInfo)
        assert isinstance(data["fundamentals"], CompanyFundamentals)

    def test_get_stock_info_invalid_symbol(self, provider):
        """测试使用无效股票代码获取信息"""
        with pytest.raises(Exception):
            provider.get_stock_info("INVALID123456")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
