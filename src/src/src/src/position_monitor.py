"""
Polymarket 持仓监控脚本（真实价格版）
使用公开 Gamma + CLOB API，无需认证
"""

import requests
import json
from typing import Optional, Dict

GAMMA_API = "https://gamma-api.polymarket.com"
CLOB_API = "https://clob.polymarket.com"

# 你的当前持仓（根据之前截图）
POSITIONS = [
    {
        "name": "New Taipei: Su Chiao-hui",
        "event_slug": "new-taipei-mayor-election-winner-20260813125857200",
        "candidate": "Su Chiao-hui",
        "side": "Yes",
        "avg_price": 0.66,
        "shares": 7.6,
        "cost": 5.0,
    },
    {
        "name": "Taichung: Johnny Chiang",
        "event_slug": "taichung-mayor-election-winner-20260813125857400",
        "candidate": "Johnny Chiang",
        "side": "Yes",
        "avg_price": 0.76,
        "shares": 6.6,
        "cost": 5.0,
    },
    {
        "name": "Taipei: Chiang Wan-an",
        "event_slug": "taipei-mayor-election-winner-20260813125857100",
        "candidate": "Chiang Wan-an",
        "side": "Yes",
        "avg_price": 0.58,
        "shares": 8.6,
        "cost": 5.0,
    },
    {
        "name": "Kaohsiung: Ko Chih-en",
        "event_slug": "kaohsiung-mayor-election-winner-20260813125857600",
        "candidate": "Ko Chih-en",
        "side": "Yes",
        "avg_price": 0.187,
        "shares": 5.3,
        "cost": 1.0,
    },
    # 气温盘：请填入正确的 slug 后取消注释
    # {
    #     "name": "Wuhan highest temp",
    #     "event_slug": "highest-temperature-in-wuhan-on-november-28-2026",
    #     "candidate": "25°C",  # 或你实际买的区间
    #     "side": "Yes",
    #     "avg_price": 0.25,
    #     "shares": 4.0,
    #     "cost": 1.0,
    # },
]

def get_event_markets(event_slug: str) -> list:
    """获取事件下的所有市场"""
    resp = requests.get(
        f"{GAMMA_API}/events",
        params={"slug": event_slug},
        timeout=10
    )
    resp.raise_for_status()
    events = resp.json()
    if not events:
        return []
    return events[0].get("markets", [])

def get_yes_price_for_candidate(event_slug: str, candidate: str) -> Optional[float]:
    """根据候选人名字获取 Yes 价格"""
    markets = get_event_markets(event_slug)
    for m in markets:
        if candidate.lower() in m.get("question", "").lower() or \
           candidate.lower() in m.get("groupItemTitle", "").lower():
            try:
                token_ids = json.loads(m.get("clobTokenIds", "[]"))
                outcomes = json.loads(m.get("outcomes", "[]"))
                yes_idx = outcomes.index("Yes") if "Yes" in outcomes else 0
                yes_token = token_ids[yes_idx]
                
                price_resp = requests.get(
                    f"{CLOB_API}/price",
                    params={"token_id": yes_token, "side": "BUY"},
                    timeout=10
                )
                price_resp.raise_for_status()
                return float(price_resp.json().get("price", 0))
            except Exception as e:
                print(f"  解析失败: {e}")
                return None
    return None

def check_positions():
    print("=" * 60)
    print("Polymarket 持仓监控")
    print("=" * 60)
    
    alerts = []
    for pos in POSITIONS:
        print(f"\n{pos['name']}")
        current = get_yes_price_for_candidate(pos["event_slug"], pos["candidate"])
        
        if current is None:
            print("  无法获取价格")
            continue
        
        pnl = (current - pos["avg_price"]) * pos["shares"]
        pnl_pct = (current - pos["avg_price"]) / pos["avg_price"] * 100 if pos["avg_price"] else 0
        change = (current - pos["avg_price"]) * 100  # 百分点
        
        print(f"  成本: {pos['avg_price']:.2f}¢  →  当前: {current:.2f}¢")
        print(f"  份数: {pos['shares']}  盈亏: ${pnl:.2f} ({pnl_pct:+.1f}%)")
        
        if abs(change) >= 10:
            alerts.append(f"⚠️ 异动: {pos['name']} 价格变动 {change:+.1f} 个百分点")
    
    print("\n" + "=" * 60)
    if alerts:
        print("【异动提醒】")
        for a in alerts:
            print(a)
    else:
        print("暂无显著异动（≥10个百分点）")
    print("=" * 60)

if __name__ == "__main__":
    check_positions()
