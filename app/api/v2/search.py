"""
资产搜索 API
提供符号模糊搜索功能
"""
import logging
from typing import List, Optional
from fastapi import APIRouter, Query, HTTPException
from pydantic import BaseModel, Field
import pandas as pd
from io import StringIO
import requests

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v2", tags=["search"])


# ==================== 响应模型 ====================

class SearchResultItem(BaseModel):
    """搜索结果单项"""
    symbol: str = Field(..., description="资产代码")
    name: str = Field(..., description="资产名称")
    exchange: str = Field(..., description="交易所代码")
    type: str = Field(default="EQUITY", description="资产类型")
    currency: str = Field(default="USD", description="货币")
    country: str = Field(default="United States", description="国家")

    class Config:
        json_schema_extra = {
            "example": {
                "symbol": "AAPL",
                "name": "Apple Inc.",
                "exchange": "NASDAQ",
                "type": "EQUITY",
                "currency": "USD",
                "country": "United States"
            }
        }


class SearchResponse(BaseModel):
    """搜索响应"""
    data: List[SearchResultItem] = Field(..., description="搜索结果列表")
    count: int = Field(..., description="结果数量")
    query: str = Field(..., description="搜索关键词")

    class Config:
        json_schema_extra = {
            "example": {
                "data": [
                    {
                        "symbol": "AAPL",
                        "name": "Apple Inc.",
                        "exchange": "NASDAQ",
                        "type": "EQUITY",
                        "currency": "USD",
                        "country": "United States"
                    }
                ],
                "count": 1,
                "query": "apple"
            }
        }


# ==================== 符号数据加载器 ====================

class SymbolDataLoader:
    """符号数据加载器 - 从在线CSV加载交易所符号列表"""

    def __init__(self):
        self.symbols_df: Optional[pd.DataFrame] = None
        self._loaded = False

    def load_symbols(self) -> pd.DataFrame:
        """
        加载符号列表（懒加载）
        从NASDAQ FTP下载美股符号列表
        """
        if self._loaded and self.symbols_df is not None:
            return self.symbols_df

        try:
            logger.info("Loading symbol list from NASDAQ FTP...")

            # NASDAQ上市股票
            nasdaq_url = "ftp://ftp.nasdaqtrader.com/symboldirectory/nasdaqlisted.txt"
            nasdaq_df = self._download_nasdaq_list(nasdaq_url, "NASDAQ")

            # 其他交易所上市股票
            other_url = "ftp://ftp.nasdaqtrader.com/symboldirectory/otherlisted.txt"
            other_df = self._download_nasdaq_list(other_url, "OTHER")

            # 合并数据
            self.symbols_df = pd.concat([nasdaq_df, other_df], ignore_index=True)
            self._loaded = True

            logger.info(f"Loaded {len(self.symbols_df)} symbols successfully")
            return self.symbols_df

        except Exception as e:
            logger.error(f"Failed to load symbols: {e}")
            # 返回空DataFrame作为降级方案
            self.symbols_df = pd.DataFrame(columns=['symbol', 'name', 'exchange', 'type', 'currency', 'country'])
            self._loaded = True
            return self.symbols_df

    def _download_nasdaq_list(self, url: str, default_exchange: str) -> pd.DataFrame:
        """
        下载并解析NASDAQ符号列表

        Args:
            url: 数据源URL
            default_exchange: 默认交易所名称

        Returns:
            符号DataFrame
        """
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            # 读取CSV（使用管道符分隔）
            df = pd.read_csv(StringIO(response.text), sep='|')

            # 移除最后一行（通常是文件创建时间信息）
            df = df[:-1]

            # 标准化列名
            if default_exchange == "NASDAQ":
                result_df = pd.DataFrame({
                    'symbol': df['Symbol'],
                    'name': df['Security Name'],
                    'exchange': 'NASDAQ',
                    'type': df.get('ETF', 'N').apply(lambda x: 'ETF' if x == 'Y' else 'EQUITY'),
                    'currency': 'USD',
                    'country': 'United States'
                })
            else:
                # 其他交易所
                result_df = pd.DataFrame({
                    'symbol': df['ACT Symbol'],
                    'name': df['Security Name'],
                    'exchange': df.get('Exchange', default_exchange),
                    'type': df.get('ETF', 'N').apply(lambda x: 'ETF' if x == 'Y' else 'EQUITY'),
                    'currency': 'USD',
                    'country': 'United States'
                })

            # 过滤无效数据
            result_df = result_df.dropna(subset=['symbol', 'name'])

            return result_df

        except Exception as e:
            logger.warning(f"Failed to download from {url}: {e}")
            return pd.DataFrame(columns=['symbol', 'name', 'exchange', 'type', 'currency', 'country'])

    def search(self, query: str, market: Optional[str] = None, limit: int = 30) -> List[SearchResultItem]:
        """
        搜索符号

        Args:
            query: 搜索关键词（symbol或name）
            market: 市场过滤（US/HK/CN）
            limit: 返回数量限制

        Returns:
            搜索结果列表
        """
        df = self.load_symbols()

        if df.empty:
            return []

        # 大小写不敏感的模糊匹配
        query_upper = query.upper()
        mask = (
            df['symbol'].str.upper().str.contains(query_upper, na=False) |
            df['name'].str.upper().str.contains(query_upper, na=False)
        )

        results_df = df[mask]

        # 市场过滤（当前只支持美股，未来可扩展）
        if market and market.upper() == "US":
            # 已经是美股数据，无需额外过滤
            pass
        elif market:
            # 其他市场暂不支持，返回空
            return []

        # 限制返回数量
        results_df = results_df.head(limit)

        # 转换为响应模型
        results = []
        for _, row in results_df.iterrows():
            results.append(SearchResultItem(
                symbol=row['symbol'],
                name=row['name'],
                exchange=row['exchange'],
                type=row.get('type', 'EQUITY'),
                currency=row.get('currency', 'USD'),
                country=row.get('country', 'United States')
            ))

        return results


# 全局符号加载器实例（单例模式）
symbol_loader = SymbolDataLoader()


# ==================== API 端点 ====================

@router.get("/search", response_model=SearchResponse)
async def search_symbols(
    query: str = Query(..., min_length=1, description="搜索关键词（symbol或name）"),
    market: Optional[str] = Query(None, description="市场过滤（US/HK/CN），可选"),
    limit: int = Query(30, ge=1, le=100, description="返回数量限制（1-100）")
) -> SearchResponse:
    """
    搜索资产符号

    **功能**：
    - 按symbol或name模糊匹配
    - 支持市场过滤（当前仅支持US市场）
    - 返回匹配的资产列表

    **数据来源**：
    - 美股：NASDAQ官方FTP符号列表
    - 港股/A股：待扩展（需要额外数据源）

    **示例**：
    - 搜索Apple：`/api/v2/search?query=apple&limit=5`
    - 搜索TSLA：`/api/v2/search?query=TSLA`
    - 限定美股：`/api/v2/search?query=tech&market=US`
    """
    try:
        logger.info(f"Searching symbols: query='{query}', market={market}, limit={limit}")

        # 执行搜索
        results = symbol_loader.search(query, market, limit)

        return SearchResponse(
            data=results,
            count=len(results),
            query=query
        )

    except Exception as e:
        logger.error(f"Search error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"搜索失败: {str(e)}"
        )
