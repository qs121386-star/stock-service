# 统一资产信息查询服务

一个基于 FastAPI 的资产信息查询后端服务，支持股票、ETF、指数、大宗商品等多种资产类型的实时信息查询。

## 特性

- **统一资产接口**：支持股票、ETF、指数、大宗商品等多种资产类型
- **面向对象设计**：采用 OOP 设计模式，体现封装、继承和多态
- **可扩展架构**：使用抽象基类和依赖注入，方便扩展新的数据源
- **智能缓存机制**：内存缓存减少 95% 以上的 API 调用，避免速率限制
- **自动重试机制**：指数退避策略处理临时失败和速率限制
- **请求延迟控制**：自动控制请求频率，避免触发 API 限制
- **双版本 API**：V1 (股票专用) 和 V2 (统一资产) 双版本共存，保持向后兼容
- **RESTful API**：提供标准的 REST 接口
- **自动文档**：集成 Swagger UI 和 ReDoc
- **类型安全**：使用 Pydantic 进行数据验证
- **异步支持**：基于 FastAPI 的异步特性

## 支持的资产类型

- **股票 (Stocks)**：美股、港股、A股等全球股票
- **ETF (Exchange-Traded Funds)**：各类交易所交易基金
- **指数 (Indices)**：标普500、纳斯达克、恒生等主要指数
- **大宗商品 (Commodities)**：黄金、原油、天然气等期货

## 项目结构

```
stock_service/
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastAPI 应用入口
│   ├── models/                      # 数据模型
│   │   ├── __init__.py
│   │   ├── base_asset.py           # 资产基类
│   │   ├── stock.py                # 股票模型
│   │   ├── etf.py                  # ETF模型
│   │   ├── index.py                # 指数模型
│   │   └── commodity.py            # 商品模型
│   ├── providers/                   # 数据提供者（多态）
│   │   ├── __init__.py
│   │   ├── base.py                 # 抽象基类
│   │   ├── yfinance_provider.py    # 基础提供者
│   │   ├── yfinance_provider_enhanced.py  # 增强提供者
│   │   └── unified_asset_provider.py      # 统一资产提供者
│   ├── services/                    # 业务逻辑层
│   │   ├── __init__.py
│   │   ├── stock_service.py        # 股票服务
│   │   └── asset_service.py        # 统一资产服务
│   ├── api/                         # API 路由
│   │   ├── __init__.py
│   │   ├── routes.py               # V1 API 路由
│   │   └── asset_routes.py         # V2 API 路由
│   └── utils/                       # 工具类
│       ├── __init__.py
│       ├── cache.py                # 缓存工具
│       └── exchange_mapping.py     # 交易所映射
├── tests/                           # 测试
│   ├── __init__.py
│   ├── test_providers.py
│   ├── test_services.py
│   └── test_api.py
├── config.py                        # 配置管理
├── requirements.txt                 # 依赖项
├── .env.example                    # 环境变量示例
├── .gitignore
├── start_server.py                 # 启动脚本
├── example_usage.py                # 使用示例
├── README.md
└── API_GUIDE.md                    # API 详细指南
```

## 面向对象设计说明

### 1. 封装（Encapsulation）
- **数据模型封装**：使用 Pydantic 模型封装资产数据结构
- **业务逻辑封装**：Service 类封装业务逻辑，隐藏实现细节
- **配置封装**：Settings 类封装应用配置

### 2. 继承（Inheritance）
- **资产模型继承**：所有资产类型继承自 `BaseAssetInfo` 和 `BaseAssetFundamentals`
- **数据提供者继承**：所有数据提供者继承自 `BaseStockProvider` 抽象基类
- **配置类继承**：不同环境配置继承自基础 `Settings` 类

### 3. 多态（Polymorphism）
- **数据源多态**：通过 `BaseStockProvider` 接口，可以透明地切换不同数据源
- **依赖注入**：Service 接收抽象类型，具体实现在运行时决定
- **统一接口**：所有资产类型使用相同的 API 模式

## 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境（推荐）
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境变量（可选）

```bash
# 复制示例配置文件
cp .env.example .env
```

### 3. 启动服务

```bash
# 使用启动脚本
python start_server.py

# 或使用 uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

启动后访问：
- API 文档（Swagger UI）：http://localhost:8000/docs
- API 文档（ReDoc）：http://localhost:8000/redoc
- API 根路径：http://localhost:8000/

## API 接口

### API 版本

#### V1 API (旧版) - `/api/v1`
仅支持股票，保持向后兼容。

#### V2 API (新版) - `/api/v2`
支持所有资产类型：股票、ETF、指数、大宗商品。

### V2 API 接口示例

#### 股票 (Stocks)

```bash
# 获取股票基本信息
GET /api/v2/stocks/{symbol}/basic

# 获取股票基本面信息
GET /api/v2/stocks/{symbol}/fundamentals

# 获取完整股票信息
GET /api/v2/stocks/{symbol}

# 示例
curl http://localhost:8000/api/v2/stocks/AAPL
```

#### ETF (交易所交易基金)

```bash
# 获取 ETF 信息
GET /api/v2/etfs/{symbol}

# 示例
curl http://localhost:8000/api/v2/etfs/SPY    # 标普500 ETF
curl http://localhost:8000/api/v2/etfs/QQQ    # 纳斯达克100 ETF
```

#### 指数 (Indices)

```bash
# 获取指数信息
GET /api/v2/indices/{symbol}

# 示例
curl http://localhost:8000/api/v2/indices/^GSPC  # 标普500指数
curl http://localhost:8000/api/v2/indices/^IXIC  # 纳斯达克综合指数
curl http://localhost:8000/api/v2/indices/^HSI   # 恒生指数
```

#### 大宗商品 (Commodities)

```bash
# 获取商品信息
GET /api/v2/commodities/{symbol}

# 示例
curl http://localhost:8000/api/v2/commodities/GC=F  # 黄金期货
curl http://localhost:8000/api/v2/commodities/CL=F  # 原油期货
```

### V1 API 接口（向后兼容）

```bash
# 获取股票基本信息
GET /api/v1/stocks/{symbol}/basic

# 获取公司基本面信息
GET /api/v1/stocks/{symbol}/fundamentals

# 获取完整股票信息
GET /api/v1/stocks/{symbol}

# 验证股票代码
GET /api/v1/stocks/{symbol}/validate

# 比较多个股票
POST /api/v1/stocks/compare?symbols=AAPL&symbols=MSFT

# 健康检查
GET /api/v1/health
```

## 常用资产代码示例

### 股票
- **美股**：AAPL (Apple), MSFT (Microsoft), GOOGL (Google), TSLA (Tesla)
- **港股**：0700.HK (腾讯), 9988.HK (阿里巴巴)
- **A股**：600519.SS (茅台)

### 主要指数
- `^GSPC` - 标普500
- `^IXIC` - 纳斯达克综合
- `^DJI` - 道琼斯工业
- `^VIX` - VIX 恐慌指数
- `^HSI` - 恒生指数
- `^N225` - 日经225

### 热门 ETF
- `SPY` - 标普500 ETF
- `QQQ` - 纳斯达克100 ETF
- `DIA` - 道琼斯 ETF
- `IWM` - 罗素2000 ETF
- `VTI` - 全市场 ETF

### 贵金属
- `GC=F` - 黄金期货
- `SI=F` - 白银期货
- `PL=F` - 铂金期货
- `PA=F` - 钯金期货

### 能源
- `CL=F` - 原油期货
- `NG=F` - 天然气期货

## 扩展新的数据源

项目采用面向对象设计，可以轻松扩展新的数据源：

### 1. 创建新的 Provider 类

```python
# app/providers/your_provider.py
from .base import BaseStockProvider
from ..models.stock import StockInfo, CompanyFundamentals

class YourProvider(BaseStockProvider):
    def _initialize(self) -> None:
        # 初始化逻辑
        pass

    def get_stock_info(self, symbol: str) -> StockInfo:
        # 实现获取股票信息的逻辑
        pass

    def get_company_fundamentals(self, symbol: str) -> CompanyFundamentals:
        # 实现获取基本面信息的逻辑
        pass

    def validate_symbol(self, symbol: str) -> bool:
        # 实现验证逻辑
        pass
```

### 2. 在 API 路由中使用新 Provider

```python
# app/api/routes.py
from ..providers.your_provider import YourProvider

def get_stock_service() -> StockService:
    provider = YourProvider()  # 使用新的提供者
    return StockService(provider)
```

## 测试

```bash
# 运行所有测试
pytest tests/

# 运行特定测试
pytest tests/test_api.py

# 查看覆盖率
pytest --cov=app tests/
```

## 生产部署

```bash
# 设置环境变量
export ENVIRONMENT=production

# 使用多进程运行
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 技术栈

- **FastAPI**: 现代、高性能的 Python Web 框架
- **Pydantic**: 数据验证和设置管理
- **yfinance**: 从 Yahoo Finance 获取资产数据
- **Uvicorn**: ASGI 服务器

## 架构亮点

1. **统一接口**：所有资产类型使用相同的 API 模式
2. **类型安全**：使用枚举区分资产类型
3. **代码复用**：基类封装通用逻辑
4. **易于扩展**：新增资产类型只需添加提取器
5. **缓存优化**：减少 API 调用，提升性能
6. **向后兼容**：V1 接口继续可用

## 注意事项

1. yfinance 获取数据可能受网络限制，建议配置代理
2. 部分资产可能没有完整的基本面数据
3. 数据仅供参考，不构成投资建议
4. 生产环境请配置合适的 CORS 策略
5. 建议根据需求调整缓存时间

## 文档

- [API 详细指南](API_GUIDE.md) - 完整的 API 使用说明和示例

## License

MIT License
