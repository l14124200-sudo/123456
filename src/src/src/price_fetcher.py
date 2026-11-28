"""
从 Polymarket 公开 API 获取真实价格
无需认证
"""

import requests
from typing import Dict, Optional

GAMMA_API = "https://gamma-api.polymarket.com"
CLOB_API = "https://clob.polymarket.com"

def search_markets(query: str, limit: int = 10) -> list:
    """搜索市场"""
    resp = requests.get(
        f"{GAMMA_API}/markets",
        params={"slug": query, "limit": limit, "active": True, "closed": False},
        timeout=10
    )
    resp.raise_for_status()
    return resp.json()

def get_token_price(token_id: str, side: str = "BUY") -> Optional[float]:
    """获取某个 token 的当前价格"""
    try:
        resp = requests.get(
            f"{CLOB_API}/price",
            params={"token_id": token_id, "side": side},
            timeout=10
        )
        resp.raise_for_status()
        data = resp.json()
        return float(data.get("price", 0))
    except Exception as e:
        print(f"获取价格失败: {e}")
        return None

def get_yes_price_by_slug(slug: str) -> Optional[float]:
    """通过市场 slug 获取 Yes 价格"""
    markets = search_markets(slug, limit=1)
    if not markets:
        return None
    
    market = markets[0]
    try:
        import json
        token_ids = json.loads(market.get("clobTokenIds", "[]"))
        outcomes = json.loads(market.get("outcomes", "[]"))
        yes_idx = outcomes.index("Yes") if "Yes" in outcomes else 0
        yes_token = token_ids[yes_idx]
        return get_token_price(yes_token, "BUY")
    except Exception as e:
        print(f"解析市场失败: {e}")
        return None

if __name__ == "__main__":
    # 测试示例（需要替换成真实的市场 slug）
    print("价格获取模块已就绪")
    print("使用方法: get_yes_price_by_slug('your-market-slug')")
