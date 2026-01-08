# 统一资产API使用指南

## 概述

本服务提供统一的资产信息查询接口，支持：股票、ETF、指数、大宗商品

## 面向对象设计

采用标准OOP思想：
- **封装**：数据模型与业务逻辑分离
- **继承**：所有资产类型继承自 `BaseAssetInfo` 和 `BaseAssetFundamentals`
- **多态**：统一接口处理不同资产类型，使用数据提取器模式

## API版本

### V1 API (旧版) - `/api/v1`
仅支持股票，保持向后兼容

### V2 API (新版) - `/api/v2`
支持所有资产类型：股票、ETF、指数、大宗商品

## API接口

### 股票 (Stocks)

```
GET /api/v2/stocks/{symbol}/basic        # 基本信息
GET /api/v2/stocks/{symbol}/fundamentals  # 基本面信息
GET /api/v2/stocks/{symbol}              # 完整信息
```

示例：`GET /api/v2/stocks/AAPL`

### ETF (Exchange-Traded Funds)

```
GET /api/v2/etfs/{symbol}/basic          # 基本信息
GET /api/v2/etfs/{symbol}/fundamentals   # 基本面信息
GET /api/v2/etfs/{symbol}                # 完整信息
```

示例：
- `GET /api/v2/etfs/SPY` - 标普500 ETF
- `GET /api/v2/etfs/QQQ` - 纳斯达克100 ETF
- `GET /api/v2/etfs/VTI` - 全市场ETF

### 指数 (Indices)

```
GET /api/v2/indices/{symbol}/basic        # 基本信息
GET /api/v2/indices/{symbol}/fundamentals # 基本面信息
GET /api/v2/indices/{symbol}             # 完整信息
```

示例：
- `GET /api/v2/indices/^GSPC` - 标普500指数
- `GET /api/v2/indices/^IXIC` - 纳斯达克综合指数
- `GET /api/v2/indices/^DJI` - 道琼斯指数
- `GET /api/v2/indices/^VIX` - VIX恐慌指数
- `GET /api/v2/indices/^HSI` - 恒生指数

### 大宗商品 (Commodities)

```
GET /api/v2/commodities/{symbol}/basic        # 基本信息
GET /api/v2/commodities/{symbol}/fundamentals # 基本面信息
GET /api/v2/commodities/{symbol}             # 完整信息
```

示例：
- `GET /api/v2/commodities/GC=F` - 黄金期货
- `GET /api/v2/commodities/SI=F` - 白银期货
- `GET /api/v2/commodities/PL=F` - 铂金期货
- `GET /api/v2/commodities/CL=F` - 原油期货

## 响应示例

### 股票响应

```json
{
  "basic_info": {
    "symbol": "AAPL",
    "name": "Apple Inc.",
    "asset_type": "stock",
    "exchange": "NMS",
    "exchange_full_name": "NASDAQ Global Select Market",
    "current_price": 260.33,
    "change_amount": -2.03,
    "change_percent": -0.77,
    "market_cap": 3980000000000
  },
  "fundamentals": {
    "pe_ratio": 34.85,
    "forward_pe": 28.44,
    "sector": "Technology",
    "industry": "Consumer Electronics"
  }
}
```

### ETF响应

```json
{
  "basic_info": {
    "symbol": "SPY",
    "name": "SPDR S&P 500 ETF",
    "asset_type": "etf",
    "current_price": 689.58,
    "net_asset_value": 689.53,
    "change_percent": -0.32
  },
  "fundamentals": {
    "category": "Large Blend",
    "expense_ratio": 0.0945
  }
}
```

### 指数响应

```json
{
  "basic_info": {
    "symbol": "^GSPC",
    "name": "S&P 500",
    "asset_type": "index",
    "index_value": 6920.93,
    "change_percent": -0.34
  }
}
```

### 大宗商品响应

```json
{
  "basic_info": {
    "symbol": "GC=F",
    "name": "Gold Feb 26",
    "asset_type": "commodity",
    "commodity_type": "贵金属-黄金",
    "unit": "盎司(oz)",
    "spot_price": 4430.90,
    "change_percent": -0.71
  }
}
```

## 快速开始

### 启动服务

```bash
python start_server.py
```

服务将在 `http://localhost:8000` 启动

### 访问文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 测试接口

```bash
# 股票
curl http://localhost:8000/api/v2/stocks/AAPL

# ETF
curl http://localhost:8000/api/v2/etfs/SPY

# 指数
curl http://localhost:8000/api/v2/indices/^GSPC

# 商品
curl http://localhost:8000/api/v2/commodities/GC=F
```

## 常用资产代码

### 主要指数
- `^GSPC` - 标普500
- `^IXIC` - 纳斯达克综合
- `^DJI` - 道琼斯工业
- `^VIX` - VIX恐慌指数
- `^HSI` - 恒生指数
- `^N225` - 日经225

### 热门ETF
- `SPY` - 标普500 ETF
- `QQQ` - 纳斯达克100 ETF
- `DIA` - 道琼斯ETF
- `IWM` - 罗素2000 ETF

### 贵金属
- `GC=F` - 黄金期货
- `SI=F` - 白银期货
- `PL=F` - 铂金期货
- `PA=F` - 钯金期货

### 能源
- `CL=F` - 原油期货
- `NG=F` - 天然气期货

## 架构亮点

1. **统一接口**：所有资产类型使用相同的API模式
2. **类型安全**：使用枚举区分资产类型
3. **代码复用**：基类封装通用逻辑
4. **易于扩展**：新增资产类型只需添加提取器
5. **缓存优化**：减少API调用，提升性能
6. **向后兼容**：V1接口继续可用
