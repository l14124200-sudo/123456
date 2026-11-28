"""
Polymarket 基础客户端示例
用于搞钱养家项目
"""

import os
from typing import Optional

class PolymarketClient:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("POLYMARKET_API_KEY")
    
    def get_market(self, market_id: str) -> dict:
        """获取市场信息"""
        # TODO: 接入真实 API
        return {"id": market_id, "status": "example"}
    
    def place_order(self, market_id: str, side: str, price: float, size: float) -> dict:
        """下单（示例）"""
        # 风险检查应在此处加入
        if size <= 0 or price <= 0 or price >= 1:
            raise ValueError("无效的价格或数量")
        return {"status": "simulated", "market_id": market_id, "side": side}

if __name__ == "__main__":
    client = PolymarketClient()
    print(client.get_market("example-market"))
