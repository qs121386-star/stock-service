"""
使用示例

展示如何直接使用服务类（不通过API）
以及如何扩展新的数据提供者
"""
from app.providers.yfinance_provider import YFinanceProvider
from app.providers.base import BaseStockProvider
from app.services.stock_service import StockService
from app.models.stock import StockInfo, CompanyFundamentals


def example_basic_usage():
    """
    基本使用示例
    """
    print("=" * 50)
    print("示例 1: 基本使用")
    print("=" * 50)

    # 创建数据提供者
    provider = YFinanceProvider()

    # 创建服务实例（依赖注入）
    service = StockService(provider)

    # 获取股票基本信息
    stock_info = service.get_stock_basic_info("AAPL")
    print(f"\n股票: {stock_info.name} ({stock_info.symbol})")
    print(f"当前价格: ${stock_info.current_price:.2f}")
    print(f"市值: ${stock_info.market_cap:,.0f}" if stock_info.market_cap else "市值: N/A")

    # 获取公司基本面信息
    fundamentals = service.get_company_fundamentals("AAPL")
    print(f"\n公司: {fundamentals.company_name}")
    print(f"行业: {fundamentals.industry}")
    print(f"市盈率: {fundamentals.pe_ratio:.2f}" if fundamentals.pe_ratio else "市盈率: N/A")
    print(f"股本回报率: {fundamentals.return_on_equity:.2%}" if fundamentals.return_on_equity else "ROE: N/A")


def example_complete_data():
    """
    获取完整数据示例
    """
    print("\n" + "=" * 50)
    print("示例 2: 获取完整数据")
    print("=" * 50)

    provider = YFinanceProvider()
    service = StockService(provider)

    # 获取完整数据
    complete_data = service.get_complete_stock_data("MSFT")

    print(f"\n查询时间: {complete_data.timestamp}")
    print(f"\n基本信息:")
    print(f"  股票: {complete_data.basic_info.name}")
    print(f"  价格: ${complete_data.basic_info.current_price:.2f}")

    if complete_data.fundamentals:
        print(f"\n基本面:")
        print(f"  行业: {complete_data.fundamentals.industry}")
        print(f"  市盈率: {complete_data.fundamentals.pe_ratio:.2f}" if complete_data.fundamentals.pe_ratio else "  市盈率: N/A")


def example_compare_stocks():
    """
    比较多个股票示例
    """
    print("\n" + "=" * 50)
    print("示例 3: 比较多个股票")
    print("=" * 50)

    provider = YFinanceProvider()
    service = StockService(provider)

    # 比较多个股票
    symbols = ["AAPL", "MSFT", "GOOGL"]
    comparison = service.compare_stocks(symbols)

    print("\n股票对比:")
    for symbol, info in comparison.items():
        if info:
            print(f"\n{symbol}:")
            print(f"  名称: {info.name}")
            print(f"  价格: ${info.current_price:.2f}" if info.current_price else "  价格: N/A")
            print(f"  市值: ${info.market_cap:,.0f}" if info.market_cap else "  市值: N/A")
        else:
            print(f"\n{symbol}: 数据获取失败")


def example_custom_provider():
    """
    自定义数据提供者示例（展示多态）
    """
    print("\n" + "=" * 50)
    print("示例 4: 自定义数据提供者（多态）")
    print("=" * 50)

    class CustomProvider(BaseStockProvider):
        """
        自定义数据提供者示例
        可以从其他数据源获取数据（如数据库、其他API等）
        """

        def _initialize(self):
            print("  初始化自定义数据提供者")

        def validate_symbol(self, symbol: str) -> bool:
            # 自定义验证逻辑
            return len(symbol) > 0

        def get_stock_info(self, symbol: str) -> StockInfo:
            # 这里可以从自定义数据源获取数据
            # 示例：返回模拟数据
            return StockInfo(
                symbol=symbol,
                name=f"Custom Stock {symbol}",
                current_price=100.0,
                previous_close=99.0
            )

        def get_company_fundamentals(self, symbol: str) -> CompanyFundamentals:
            # 这里可以从自定义数据源获取数据
            return CompanyFundamentals(
                symbol=symbol,
                company_name=f"Custom Company {symbol}",
                pe_ratio=20.0
            )

    # 使用自定义提供者
    custom_provider = CustomProvider()
    service = StockService(custom_provider)

    stock_info = service.get_stock_basic_info("CUSTOM")
    print(f"\n使用自定义提供者获取数据:")
    print(f"  股票: {stock_info.name}")
    print(f"  价格: ${stock_info.current_price:.2f}")


def example_switch_provider():
    """
    动态切换数据提供者示例（展示多态）
    """
    print("\n" + "=" * 50)
    print("示例 5: 动态切换数据提供者")
    print("=" * 50)

    # 创建服务实例，初始使用yfinance提供者
    provider1 = YFinanceProvider()
    service = StockService(provider1)

    print(f"\n当前提供者: {service.provider.__class__.__name__}")

    # 可以在运行时切换到其他提供者
    # provider2 = AnotherProvider()
    # service.set_provider(provider2)
    # print(f"切换后的提供者: {service.provider.__class__.__name__}")


def example_error_handling():
    """
    错误处理示例
    """
    print("\n" + "=" * 50)
    print("示例 6: 错误处理")
    print("=" * 50)

    provider = YFinanceProvider()
    service = StockService(provider)

    # 测试无效股票代码
    try:
        print("\n尝试获取无效股票代码...")
        service.get_stock_basic_info("INVALID123456")
    except ValueError as e:
        print(f"捕获到ValueError: {e}")
    except Exception as e:
        print(f"捕获到异常: {e}")

    # 验证股票代码
    print("\n验证股票代码:")
    print(f"  AAPL 是否有效: {service.validate_stock_symbol('AAPL')}")
    print(f"  INVALID 是否有效: {service.validate_stock_symbol('INVALID123456')}")


if __name__ == "__main__":
    """
    运行所有示例
    """
    print("\n" + "=" * 50)
    print("股票服务使用示例")
    print("=" * 50)

    try:
        # 运行各个示例
        example_basic_usage()
        example_complete_data()
        example_compare_stocks()
        example_custom_provider()
        example_switch_provider()
        example_error_handling()

        print("\n" + "=" * 50)
        print("所有示例运行完成！")
        print("=" * 50)

    except Exception as e:
        print(f"\n运行示例时出错: {e}")
        import traceback
        traceback.print_exc()
