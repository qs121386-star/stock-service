"""
交易所简称到全称的映射
"""

# 交易所简称到全称的映射字典
EXCHANGE_MAPPING = {
    # 美国交易所
    "NMS": "NASDAQ Global Select Market",
    "NGM": "NASDAQ Global Market",
    "NCM": "NASDAQ Capital Market",
    "NASDAQ": "NASDAQ Stock Market",
    "NYQ": "New York Stock Exchange",
    "NYSE": "New York Stock Exchange",
    "AMEX": "NYSE American",
    "BATS": "BATS Global Markets",
    "ARCA": "NYSE Arca",

    # 中国交易所
    "SHH": "上海证券交易所 (Shanghai Stock Exchange)",
    "SHG": "上海证券交易所 (Shanghai Stock Exchange)",
    "SSE": "上海证券交易所 (Shanghai Stock Exchange)",
    "SHE": "深圳证券交易所 (Shenzhen Stock Exchange)",
    "SZE": "深圳证券交易所 (Shenzhen Stock Exchange)",
    "SHZ": "深圳证券交易所 (Shenzhen Stock Exchange)",
    "HKEX": "香港交易所 (Hong Kong Stock Exchange)",
    "HKG": "香港交易所 (Hong Kong Stock Exchange)",

    # 欧洲交易所
    "LSE": "London Stock Exchange (伦敦证券交易所)",
    "FRA": "Frankfurt Stock Exchange (法兰克福证券交易所)",
    "PAR": "Euronext Paris (泛欧巴黎交易所)",
    "AMS": "Euronext Amsterdam (泛欧阿姆斯特丹交易所)",
    "SWX": "SIX Swiss Exchange (瑞士证券交易所)",

    # 亚洲其他交易所
    "JPX": "Japan Exchange Group (日本交易所集团)",
    "TYO": "Tokyo Stock Exchange (东京证券交易所)",
    "KRX": "Korea Exchange (韩国交易所)",
    "KSC": "Korea Stock Exchange (韩国证券交易所)",
    "TWO": "Taiwan Stock Exchange (台湾证券交易所)",
    "TAI": "Taiwan Stock Exchange (台湾证券交易所)",

    # 其他地区交易所
    "ASX": "Australian Securities Exchange (澳大利亚证券交易所)",
    "TSX": "Toronto Stock Exchange (多伦多证券交易所)",
    "BSE": "Bombay Stock Exchange (孟买证券交易所)",
    "NSE": "National Stock Exchange of India (印度国家证券交易所)",
}


def get_exchange_full_name(exchange_code: str) -> str:
    """
    根据交易所简称获取全称

    Args:
        exchange_code: 交易所简称代码

    Returns:
        str: 交易所全称，如果找不到映射则返回原始代码
    """
    if not exchange_code:
        return None

    # 转换为大写进行匹配
    code = exchange_code.upper()

    # 返回映射的全称，如果找不到则返回原始代码
    return EXCHANGE_MAPPING.get(code, exchange_code)
