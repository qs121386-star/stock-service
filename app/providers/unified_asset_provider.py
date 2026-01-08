"""
统一资产数据提供者
使用面向对象设计，支持多种资产类型：股票、ETF、指数、大宗商品
体现封装、继承、多态的OOP思想
"""
import logging
import time
from typing import Optional, Union
from abc import ABC, abstractmethod
import yfinance as yf

from ..models.base_asset import AssetType
from ..models.stock import StockInfoV2, StockFundamentalsV2
from ..models.etf import ETFInfo, ETFFundamentals
from ..models.index import IndexInfo, IndexFundamentals
from ..models.commodity import CommodityInfo, CommodityFundamentals
from ..utils.cache import SimpleCache
from ..utils.exchange_mapping import get_exchange_full_name


logger = logging.getLogger(__name__)


class AssetDataExtractor(ABC):
    """
    资产数据提取器抽象基类
    定义了数据提取的接口，体现OOP的封装思想
    """

    @abstractmethod
    def extract_basic_info(self, symbol: str, ticker: yf.Ticker, info: dict):
        """提取基本信息 - 子类必须实现"""
        pass

    @abstractmethod
    def extract_fundamentals(self, symbol: str, ticker: yf.Ticker, info: dict):
        """提取基本面信息 - 子类必须实现"""
        pass

    def _calculate_change(self, current_price: float, previous_close: float):
        """计算涨跌额度和幅度 - 通用逻辑"""
        if current_price is None or previous_close is None or previous_close == 0:
            return None, None
        change_amount = current_price - previous_close
        change_percent = (change_amount / previous_close) * 100
        return change_amount, change_percent

    def _get_history_extremes(self, ticker: yf.Ticker):
        """获取历史最高最低价 - 通用逻辑"""
        try:
            hist = ticker.history(period="max")
            if not hist.empty and 'High' in hist.columns and 'Low' in hist.columns:
                return float(hist['High'].max()), float(hist['Low'].min())
        except Exception as e:
            logger.warning(f"Failed to get history extremes: {e}")
        return None, None


class StockDataExtractor(AssetDataExtractor):
    """股票数据提取器 - 继承并实现抽象基类"""

    def extract_basic_info(self, symbol: str, ticker: yf.Ticker, info: dict) -> StockInfoV2:
        """提取股票基本信息"""
        current_price = info.get('currentPrice') or info.get('regularMarketPrice')
        previous_close = info.get('previousClose') or info.get('regularMarketPreviousClose')
        change_amount, change_percent = self._calculate_change(current_price, previous_close)

        exchange_code = info.get('exchange')
        exchange_full_name = get_exchange_full_name(exchange_code) if exchange_code else None

        return StockInfoV2(
            symbol=symbol.upper(),
            name=info.get('longName') or info.get('shortName'),
            asset_type=AssetType.STOCK,
            exchange=exchange_code,
            exchange_full_name=exchange_full_name,
            currency=info.get('currency'),
            current_price=current_price,
            previous_close=previous_close,
            open_price=info.get('open') or info.get('regularMarketOpen'),
            day_high=info.get('dayHigh') or info.get('regularMarketDayHigh'),
            day_low=info.get('dayLow') or info.get('regularMarketDayLow'),
            volume=info.get('volume') or info.get('regularMarketVolume'),
            change_amount=change_amount,
            change_percent=change_percent,
            market_cap=info.get('marketCap')
        )

    def extract_fundamentals(self, symbol: str, ticker: yf.Ticker, info: dict) -> StockFundamentalsV2:
        """提取股票基本面信息"""
        all_time_high, all_time_low = self._get_history_extremes(ticker)

        return StockFundamentalsV2(
            symbol=symbol.upper(),
            asset_type=AssetType.STOCK,
            company_name=info.get('longName'),
            sector=info.get('sector'),
            industry=info.get('industry'),
            pe_ratio=info.get('trailingPE'),
            forward_pe=info.get('forwardPE'),
            pb_ratio=info.get('priceToBook'),
            ps_ratio=info.get('priceToSalesTrailing12Months'),
            peg_ratio=info.get('pegRatio'),
            profit_margin=info.get('profitMargins'),
            operating_margin=info.get('operatingMargins'),
            return_on_assets=info.get('returnOnAssets'),
            return_on_equity=info.get('returnOnEquity'),
            total_revenue=info.get('totalRevenue'),
            revenue_per_share=info.get('revenuePerShare'),
            earnings_per_share=info.get('trailingEps'),
            total_debt=info.get('totalDebt'),
            total_cash=info.get('totalCash'),
            debt_to_equity=info.get('debtToEquity'),
            current_ratio=info.get('currentRatio'),
            dividend_rate=info.get('dividendRate'),
            dividend_yield=info.get('dividendYield'),
            payout_ratio=info.get('payoutRatio'),
            book_value=info.get('bookValue'),
            price_to_book=info.get('priceToBook'),
            beta=info.get('beta'),
            fifty_two_week_high=info.get('fiftyTwoWeekHigh'),
            fifty_two_week_low=info.get('fiftyTwoWeekLow'),
            all_time_high=all_time_high,
            all_time_low=all_time_low
        )


class ETFDataExtractor(AssetDataExtractor):
    """ETF数据提取器 - 继承并实现抽象基类"""

    def extract_basic_info(self, symbol: str, ticker: yf.Ticker, info: dict) -> ETFInfo:
        """提取ETF基本信息"""
        current_price = info.get('currentPrice') or info.get('regularMarketPrice') or info.get('navPrice')
        previous_close = info.get('previousClose') or info.get('regularMarketPreviousClose')
        change_amount, change_percent = self._calculate_change(current_price, previous_close)

        exchange_code = info.get('exchange')
        exchange_full_name = get_exchange_full_name(exchange_code) if exchange_code else None

        return ETFInfo(
            symbol=symbol.upper(),
            name=info.get('longName') or info.get('shortName'),
            asset_type=AssetType.ETF,
            exchange=exchange_code,
            exchange_full_name=exchange_full_name,
            currency=info.get('currency'),
            current_price=current_price,
            previous_close=previous_close,
            open_price=info.get('open') or info.get('regularMarketOpen'),
            day_high=info.get('dayHigh') or info.get('regularMarketDayHigh'),
            day_low=info.get('dayLow') or info.get('regularMarketDayLow'),
            volume=info.get('volume') or info.get('regularMarketVolume'),
            change_amount=change_amount,
            change_percent=change_percent,
            net_asset_value=info.get('navPrice'),
            total_assets=info.get('totalAssets'),
            ytd_return=info.get('ytdReturn')
        )

    def extract_fundamentals(self, symbol: str, ticker: yf.Ticker, info: dict) -> ETFFundamentals:
        """提取ETF基本面信息"""
        all_time_high, all_time_low = self._get_history_extremes(ticker)

        return ETFFundamentals(
            symbol=symbol.upper(),
            asset_type=AssetType.ETF,
            category=info.get('category'),
            expense_ratio=info.get('annualReportExpenseRatio'),
            inception_date=info.get('fundInceptionDate'),
            average_volume=info.get('averageVolume'),
            pe_ratio=info.get('trailingPE'),
            beta=info.get('beta'),
            fifty_two_week_high=info.get('fiftyTwoWeekHigh'),
            fifty_two_week_low=info.get('fiftyTwoWeekLow'),
            all_time_high=all_time_high,
            all_time_low=all_time_low
        )


class IndexDataExtractor(AssetDataExtractor):
    """指数数据提取器 - 继承并实现抽象基类"""

    def extract_basic_info(self, symbol: str, ticker: yf.Ticker, info: dict) -> IndexInfo:
        """提取指数基本信息"""
        current_price = info.get('currentPrice') or info.get('regularMarketPrice')
        previous_close = info.get('previousClose') or info.get('regularMarketPreviousClose')
        change_amount, change_percent = self._calculate_change(current_price, previous_close)

        exchange_code = info.get('exchange')
        exchange_full_name = get_exchange_full_name(exchange_code) if exchange_code else None

        return IndexInfo(
            symbol=symbol.upper(),
            name=info.get('longName') or info.get('shortName'),
            asset_type=AssetType.INDEX,
            exchange=exchange_code,
            exchange_full_name=exchange_full_name,
            currency=info.get('currency'),
            current_price=current_price,
            previous_close=previous_close,
            open_price=info.get('open') or info.get('regularMarketOpen'),
            day_high=info.get('dayHigh') or info.get('regularMarketDayHigh'),
            day_low=info.get('dayLow') or info.get('regularMarketDayLow'),
            volume=info.get('volume') or info.get('regularMarketVolume'),
            change_amount=change_amount,
            change_percent=change_percent,
            index_value=current_price,
            ytd_return=info.get('ytdReturn'),
            market_status=info.get('marketState')
        )

    def extract_fundamentals(self, symbol: str, ticker: yf.Ticker, info: dict) -> IndexFundamentals:
        """提取指数基本面信息"""
        all_time_high, all_time_low = self._get_history_extremes(ticker)

        return IndexFundamentals(
            symbol=symbol.upper(),
            asset_type=AssetType.INDEX,
            components_count=info.get('componentsCount'),
            market_cap=info.get('marketCap'),
            average_pe=info.get('trailingPE'),
            average_dividend_yield=info.get('dividendYield'),
            fifty_two_week_high=info.get('fiftyTwoWeekHigh'),
            fifty_two_week_low=info.get('fiftyTwoWeekLow'),
            all_time_high=all_time_high,
            all_time_low=all_time_low
        )


class CommodityDataExtractor(AssetDataExtractor):
    """大宗商品数据提取器 - 继承并实现抽象基类"""

    def extract_basic_info(self, symbol: str, ticker: yf.Ticker, info: dict) -> CommodityInfo:
        """提取商品基本信息"""
        current_price = info.get('currentPrice') or info.get('regularMarketPrice')
        previous_close = info.get('previousClose') or info.get('regularMarketPreviousClose')
        change_amount, change_percent = self._calculate_change(current_price, previous_close)

        exchange_code = info.get('exchange')
        exchange_full_name = get_exchange_full_name(exchange_code) if exchange_code else None

        # 判断商品类型
        commodity_type = self._detect_commodity_type(symbol, info)

        return CommodityInfo(
            symbol=symbol.upper(),
            name=info.get('longName') or info.get('shortName'),
            asset_type=AssetType.COMMODITY,
            exchange=exchange_code,
            exchange_full_name=exchange_full_name,
            currency=info.get('currency'),
            current_price=current_price,
            previous_close=previous_close,
            open_price=info.get('open') or info.get('regularMarketOpen'),
            day_high=info.get('dayHigh') or info.get('regularMarketDayHigh'),
            day_low=info.get('dayLow') or info.get('regularMarketDayLow'),
            volume=info.get('volume') or info.get('regularMarketVolume'),
            change_amount=change_amount,
            change_percent=change_percent,
            commodity_type=commodity_type,
            unit=self._get_commodity_unit(commodity_type),
            spot_price=current_price
        )

    def extract_fundamentals(self, symbol: str, ticker: yf.Ticker, info: dict) -> CommodityFundamentals:
        """提取商品基本面信息"""
        all_time_high, all_time_low = self._get_history_extremes(ticker)

        return CommodityFundamentals(
            symbol=symbol.upper(),
            asset_type=AssetType.COMMODITY,
            ytd_return=info.get('ytdReturn'),
            average_volume=info.get('averageVolume'),
            fifty_two_week_high=info.get('fiftyTwoWeekHigh'),
            fifty_two_week_low=info.get('fiftyTwoWeekLow'),
            all_time_high=all_time_high,
            all_time_low=all_time_low
        )

    def _detect_commodity_type(self, symbol: str, info: dict) -> str:
        """检测商品类型"""
        name = (info.get('longName') or info.get('shortName') or symbol).lower()
        if 'gold' in name or 'gc=' in symbol.lower():
            return "贵金属-黄金"
        elif 'silver' in name or 'si=' in symbol.lower():
            return "贵金属-白银"
        elif 'platinum' in name or 'pl=' in symbol.lower():
            return "贵金属-铂金"
        elif 'oil' in name or 'crude' in name or 'cl=' in symbol.lower():
            return "能源-原油"
        elif 'gas' in name or 'ng=' in symbol.lower():
            return "能源-天然气"
        return "其他"

    def _get_commodity_unit(self, commodity_type: str) -> str:
        """获取商品单位"""
        if "黄金" in commodity_type or "白银" in commodity_type or "铂金" in commodity_type:
            return "盎司(oz)"
        elif "原油" in commodity_type:
            return "桶(barrel)"
        elif "天然气" in commodity_type:
            return "百万英热单位(MMBtu)"
        return "单位"


class UnifiedAssetProvider:
    """
    统一资产数据提供者
    使用多态处理不同资产类型，体现OOP的多态思想
    """

    def __init__(self, config: dict = None):
        """初始化提供者"""
        self.config = config or {}
        cache_ttl = self.config.get('cache_ttl', 300)
        self._cache = SimpleCache(default_ttl=cache_ttl)

        # 重试配置
        self._max_retries = self.config.get('max_retries', 3)
        self._retry_delay = self.config.get('retry_delay', 2)
        self._request_delay = self.config.get('request_delay', 1)
        self._last_request_time = 0

        # 数据提取器映射 - 体现多态
        self._extractors = {
            AssetType.STOCK: StockDataExtractor(),
            AssetType.ETF: ETFDataExtractor(),
            AssetType.INDEX: IndexDataExtractor(),
            AssetType.COMMODITY: CommodityDataExtractor()
        }

        logger.info("UnifiedAssetProvider initialized")

    def _wait_for_rate_limit(self) -> None:
        """等待以避免速率限制"""
        current_time = time.time()
        time_since_last_request = current_time - self._last_request_time

        if time_since_last_request < self._request_delay:
            sleep_time = self._request_delay - time_since_last_request
            time.sleep(sleep_time)

        self._last_request_time = time.time()

    def _retry_on_failure(self, func, *args, **kwargs):
        """重试包装器"""
        last_exception = None

        for attempt in range(self._max_retries):
            try:
                self._wait_for_rate_limit()
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                last_exception = e
                error_msg = str(e).lower()

                if 'rate limit' in error_msg or 'too many requests' in error_msg:
                    wait_time = self._retry_delay * (2 ** attempt)
                    logger.warning(f"Rate limit hit, waiting {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    raise

        raise last_exception

    def get_asset_info(
        self,
        symbol: str,
        asset_type: AssetType
    ) -> Union[StockInfoV2, ETFInfo, IndexInfo, CommodityInfo]:
        """
        获取资产基本信息 - 使用多态处理不同资产类型

        Args:
            symbol: 资产代码
            asset_type: 资产类型

        Returns:
            对应资产类型的基本信息对象
        """
        cache_key = f"{asset_type}_{symbol}_info"
        cached_data = self._cache.get(cache_key)
        if cached_data is not None:
            logger.info(f"Using cached info for {symbol}")
            return cached_data

        try:
            def _get_info():
                ticker = yf.Ticker(symbol)
                info = ticker.info

                # 使用多态 - 根据资产类型选择对应的提取器
                extractor = self._extractors.get(asset_type)
                if not extractor:
                    raise ValueError(f"Unsupported asset type: {asset_type}")

                return extractor.extract_basic_info(symbol, ticker, info)

            asset_info = self._retry_on_failure(_get_info)
            self._cache.set(cache_key, asset_info)
            logger.info(f"Successfully retrieved info for {symbol}")
            return asset_info

        except Exception as e:
            logger.error(f"Failed to get info for {symbol}: {str(e)}")
            raise Exception(f"Failed to retrieve asset information: {str(e)}")

    def get_asset_fundamentals(
        self,
        symbol: str,
        asset_type: AssetType
    ) -> Union[StockFundamentalsV2, ETFFundamentals, IndexFundamentals, CommodityFundamentals]:
        """
        获取资产基本面信息 - 使用多态处理不同资产类型

        Args:
            symbol: 资产代码
            asset_type: 资产类型

        Returns:
            对应资产类型的基本面信息对象
        """
        cache_key = f"{asset_type}_{symbol}_fundamentals"
        cached_data = self._cache.get(cache_key)
        if cached_data is not None:
            logger.info(f"Using cached fundamentals for {symbol}")
            return cached_data

        try:
            def _get_fundamentals():
                ticker = yf.Ticker(symbol)
                info = ticker.info

                # 使用多态 - 根据资产类型选择对应的提取器
                extractor = self._extractors.get(asset_type)
                if not extractor:
                    raise ValueError(f"Unsupported asset type: {asset_type}")

                return extractor.extract_fundamentals(symbol, ticker, info)

            fundamentals = self._retry_on_failure(_get_fundamentals)
            self._cache.set(cache_key, fundamentals)
            logger.info(f"Successfully retrieved fundamentals for {symbol}")
            return fundamentals

        except Exception as e:
            logger.error(f"Failed to get fundamentals for {symbol}: {str(e)}")
            raise Exception(f"Failed to retrieve asset fundamentals: {str(e)}")

    def clear_cache(self) -> None:
        """清空缓存"""
        self._cache.clear()
        logger.info("Cache cleared")
