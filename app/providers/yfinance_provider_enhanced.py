"""
增强版yfinance数据提供者
添加了缓存和重试机制来处理速率限制问题
"""
import logging
import time
from typing import Optional
import yfinance as yf
from .base import BaseStockProvider
from ..models.stock import StockInfo, CompanyFundamentals
from ..utils.cache import SimpleCache
from ..utils.exchange_mapping import get_exchange_full_name


logger = logging.getLogger(__name__)


class YFinanceProviderEnhanced(BaseStockProvider):
    """
    增强版yfinance数据提供者

    新增功能：
    1. 内存缓存 - 减少API调用
    2. 重试机制 - 处理临时失败
    3. 请求延迟 - 避免速率限制
    """

    def _initialize(self) -> None:
        """初始化增强版提供者"""
        logger.info("YFinanceProviderEnhanced initialized with caching")

        # 从配置获取缓存TTL，默认5分钟
        cache_ttl = self.config.get('cache_ttl', 300)
        self._cache = SimpleCache(default_ttl=cache_ttl)

        # 重试配置
        self._max_retries = self.config.get('max_retries', 3)
        self._retry_delay = self.config.get('retry_delay', 2)  # 秒

        # 请求延迟（避免速率限制）
        self._request_delay = self.config.get('request_delay', 1)  # 秒
        self._last_request_time = 0

    def _wait_for_rate_limit(self) -> None:
        """
        等待以避免速率限制

        在每次API请求前调用，确保请求之间有足够的间隔
        """
        current_time = time.time()
        time_since_last_request = current_time - self._last_request_time

        if time_since_last_request < self._request_delay:
            sleep_time = self._request_delay - time_since_last_request
            logger.debug(f"Rate limit wait: {sleep_time:.2f}s")
            time.sleep(sleep_time)

        self._last_request_time = time.time()

    def _retry_on_failure(self, func, *args, **kwargs):
        """
        重试包装器

        Args:
            func: 要执行的函数
            *args, **kwargs: 函数参数

        Returns:
            函数执行结果

        Raises:
            Exception: 重试失败后抛出最后一次的异常
        """
        last_exception = None

        for attempt in range(self._max_retries):
            try:
                # 等待以避免速率限制
                self._wait_for_rate_limit()

                # 执行函数
                result = func(*args, **kwargs)
                return result

            except Exception as e:
                last_exception = e
                error_msg = str(e).lower()

                # 检查是否是速率限制错误
                if 'rate limit' in error_msg or 'too many requests' in error_msg:
                    # 指数退避
                    wait_time = self._retry_delay * (2 ** attempt)
                    logger.warning(
                        f"Rate limit hit, attempt {attempt + 1}/{self._max_retries}. "
                        f"Waiting {wait_time}s before retry..."
                    )
                    time.sleep(wait_time)
                else:
                    # 其他错误，直接抛出
                    logger.error(f"Non-rate-limit error: {e}")
                    raise

        # 所有重试都失败
        logger.error(f"All {self._max_retries} retry attempts failed")
        raise last_exception

    def validate_symbol(self, symbol: str) -> bool:
        """验证股票代码"""
        if not symbol or not isinstance(symbol, str):
            return False

        # 检查缓存
        cache_key = f"validate_{symbol}"
        cached_result = self._cache.get(cache_key)
        if cached_result is not None:
            return cached_result

        try:
            def _validate():
                ticker = yf.Ticker(symbol)
                info = ticker.info
                return 'symbol' in info or 'shortName' in info

            result = self._retry_on_failure(_validate)

            # 缓存验证结果（较长的TTL，因为股票代码不会频繁变化）
            self._cache.set(cache_key, result, ttl=3600)  # 1小时
            return result

        except Exception as e:
            logger.warning(f"Symbol validation failed for {symbol}: {str(e)}")
            return False

    def get_stock_info(self, symbol: str) -> StockInfo:
        """
        获取股票基本信息（带缓存）

        Args:
            symbol: 股票代码

        Returns:
            StockInfo: 股票基本信息

        Raises:
            Exception: 当获取数据失败时
        """
        # 检查缓存
        cache_key = f"stock_info_{symbol}"
        cached_data = self._cache.get(cache_key)
        if cached_data is not None:
            logger.info(f"Using cached stock info for {symbol}")
            return cached_data

        try:
            def _get_info():
                ticker = yf.Ticker(symbol)
                info = ticker.info

                # 获取价格信息
                current_price = info.get('currentPrice') or info.get('regularMarketPrice')
                previous_close = info.get('previousClose') or info.get('regularMarketPreviousClose')

                # 计算涨跌额度和涨跌幅度
                change_amount = None
                change_percent = None
                if current_price is not None and previous_close is not None and previous_close != 0:
                    change_amount = current_price - previous_close
                    change_percent = (change_amount / previous_close) * 100

                # 获取交易所信息
                exchange_code = info.get('exchange')
                exchange_full_name = get_exchange_full_name(exchange_code) if exchange_code else None

                stock_info = StockInfo(
                    symbol=symbol.upper(),
                    name=info.get('longName') or info.get('shortName'),
                    exchange=exchange_code,
                    exchange_full_name=exchange_full_name,
                    currency=info.get('currency'),
                    current_price=current_price,
                    previous_close=previous_close,
                    open_price=info.get('open') or info.get('regularMarketOpen'),
                    day_high=info.get('dayHigh') or info.get('regularMarketDayHigh'),
                    day_low=info.get('dayLow') or info.get('regularMarketDayLow'),
                    volume=info.get('volume') or info.get('regularMarketVolume'),
                    market_cap=info.get('marketCap'),
                    change_amount=change_amount,
                    change_percent=change_percent
                )
                return stock_info

            stock_info = self._retry_on_failure(_get_info)

            # 缓存数据
            self._cache.set(cache_key, stock_info)

            logger.info(f"Successfully retrieved stock info for {symbol}")
            return stock_info

        except Exception as e:
            logger.error(f"Failed to get stock info for {symbol}: {str(e)}")
            raise Exception(f"Failed to retrieve stock information: {str(e)}")

    def get_company_fundamentals(self, symbol: str) -> CompanyFundamentals:
        """
        获取公司基本面信息（带缓存）

        Args:
            symbol: 股票代码

        Returns:
            CompanyFundamentals: 公司基本面信息

        Raises:
            Exception: 当获取数据失败时
        """
        # 检查缓存
        cache_key = f"fundamentals_{symbol}"
        cached_data = self._cache.get(cache_key)
        if cached_data is not None:
            logger.info(f"Using cached fundamentals for {symbol}")
            return cached_data

        try:
            def _get_fundamentals():
                ticker = yf.Ticker(symbol)
                info = ticker.info

                # 获取历史数据来计算全历史最高最低价（使用最大可用期限）
                all_time_high = None
                all_time_low = None
                try:
                    # 下载历史数据 (尽可能获取全部历史)
                    hist = ticker.history(period="max")
                    if not hist.empty and 'High' in hist.columns and 'Low' in hist.columns:
                        all_time_high = float(hist['High'].max())
                        all_time_low = float(hist['Low'].min())
                except Exception as e:
                    logger.warning(f"Failed to get all-time high/low for {symbol}: {e}")

                fundamentals = CompanyFundamentals(
                    symbol=symbol.upper(),
                    company_name=info.get('longName'),
                    sector=info.get('sector'),
                    industry=info.get('industry'),

                    # 估值指标
                    pe_ratio=info.get('trailingPE'),
                    forward_pe=info.get('forwardPE'),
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
                    fifty_two_week_low=info.get('fiftyTwoWeekLow'),
                    all_time_high=all_time_high,
                    all_time_low=all_time_low
                )
                return fundamentals

            fundamentals = self._retry_on_failure(_get_fundamentals)

            # 缓存数据
            self._cache.set(cache_key, fundamentals)

            logger.info(f"Successfully retrieved fundamentals for {symbol}")
            return fundamentals

        except Exception as e:
            logger.error(f"Failed to get fundamentals for {symbol}: {str(e)}")
            raise Exception(f"Failed to retrieve company fundamentals: {str(e)}")

    def clear_cache(self) -> None:
        """清空缓存"""
        self._cache.clear()
        logger.info("Cache cleared")

    def get_cache_stats(self):
        """获取缓存统计信息"""
        return self._cache.get_stats()
