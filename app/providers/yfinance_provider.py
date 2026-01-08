"""
基于yfinance的股票数据提供者实现
体现面向对象的继承和多态
"""
import logging
from typing import Optional
import yfinance as yf
from .base import BaseStockProvider
from ..models.stock import StockInfo, CompanyFundamentals


logger = logging.getLogger(__name__)


class YFinanceProvider(BaseStockProvider):
    """
    使用yfinance库获取股票数据的具体实现类

    继承自BaseStockProvider，实现了所有抽象方法
    体现了面向对象的继承和多态特性
    """

    def _initialize(self) -> None:
        """
        初始化yfinance提供者

        体现封装：初始化逻辑对外部隐藏
        """
        logger.info("YFinanceProvider initialized")
        # 可以在这里设置yfinance的配置
        self.session = None  # 可选：创建共享的requests session以提高性能

    def validate_symbol(self, symbol: str) -> bool:
        """
        验证股票代码是否有效

        Args:
            symbol: 股票代码

        Returns:
            bool: 股票代码是否有效
        """
        if not symbol or not isinstance(symbol, str):
            return False

        try:
            ticker = yf.Ticker(symbol)
            # 尝试获取基本信息来验证代码是否有效
            info = ticker.info
            return 'symbol' in info or 'shortName' in info
        except Exception as e:
            logger.warning(f"Symbol validation failed for {symbol}: {str(e)}")
            return False

    def get_stock_info(self, symbol: str) -> StockInfo:
        """
        获取股票基本信息

        实现了父类的抽象方法，体现多态

        Args:
            symbol: 股票代码

        Returns:
            StockInfo: 股票基本信息对象

        Raises:
            ValueError: 当股票代码无效时
            Exception: 当获取数据失败时
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            # 封装数据提取逻辑
            stock_info = StockInfo(
                symbol=symbol.upper(),
                name=info.get('longName') or info.get('shortName'),
                exchange=info.get('exchange'),
                currency=info.get('currency'),
                current_price=info.get('currentPrice') or info.get('regularMarketPrice'),
                previous_close=info.get('previousClose') or info.get('regularMarketPreviousClose'),
                open_price=info.get('open') or info.get('regularMarketOpen'),
                day_high=info.get('dayHigh') or info.get('regularMarketDayHigh'),
                day_low=info.get('dayLow') or info.get('regularMarketDayLow'),
                volume=info.get('volume') or info.get('regularMarketVolume'),
                market_cap=info.get('marketCap')
            )

            logger.info(f"Successfully retrieved stock info for {symbol}")
            return stock_info

        except Exception as e:
            logger.error(f"Failed to get stock info for {symbol}: {str(e)}")
            raise Exception(f"Failed to retrieve stock information: {str(e)}")

    def get_company_fundamentals(self, symbol: str) -> CompanyFundamentals:
        """
        获取公司基本面信息

        实现了父类的抽象方法，体现多态

        Args:
            symbol: 股票代码

        Returns:
            CompanyFundamentals: 公司基本面信息对象

        Raises:
            ValueError: 当股票代码无效时
            Exception: 当获取数据失败时
        """
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            # 封装数据提取和转换逻辑
            fundamentals = CompanyFundamentals(
                symbol=symbol.upper(),
                company_name=info.get('longName'),
                sector=info.get('sector'),
                industry=info.get('industry'),

                # 估值指标
                pe_ratio=info.get('trailingPE') or info.get('forwardPE'),
                pb_ratio=info.get('priceToBook'),
                ps_ratio=info.get('priceToSalesTrailing12Months'),
                peg_ratio=info.get('pegRatio'),

                # 盈利能力指标
                profit_margin=info.get('profitMargins'),
                operating_margin=info.get('operatingMargins'),
                return_on_assets=info.get('returnOnAssets'),
                return_on_equity=info.get('returnOnEquity'),

                # 财务健康指标
                total_revenue=info.get('totalRevenue'),
                revenue_per_share=info.get('revenuePerShare'),
                earnings_per_share=info.get('trailingEps'),
                total_debt=info.get('totalDebt'),
                total_cash=info.get('totalCash'),
                debt_to_equity=info.get('debtToEquity'),
                current_ratio=info.get('currentRatio'),

                # 股息信息
                dividend_rate=info.get('dividendRate'),
                dividend_yield=info.get('dividendYield'),
                payout_ratio=info.get('payoutRatio'),

                # 其他信息
                book_value=info.get('bookValue'),
                price_to_book=info.get('priceToBook'),
                beta=info.get('beta'),
                fifty_two_week_high=info.get('fiftyTwoWeekHigh'),
                fifty_two_week_low=info.get('fiftyTwoWeekLow')
            )

            logger.info(f"Successfully retrieved fundamentals for {symbol}")
            return fundamentals

        except Exception as e:
            logger.error(f"Failed to get fundamentals for {symbol}: {str(e)}")
            raise Exception(f"Failed to retrieve company fundamentals: {str(e)}")
