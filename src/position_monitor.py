"""
Polymarket 通用持仓监控
支持任意市场，只需在 POSITIONS 列表里添加即可
使用公开 API，无需认证
"""

import requests
import json
from typing import Optional, List, Dict
from datetime import datetime

GAMMA_API = "https://gamma-api.polymarket.com"
CLOB_API = "https://clob.polymarket.com"

# ============================================================
# 在这里添加你的持仓（以后买新盘直接往这里加就行）
# ============================================================
POSITIONS: List[Dict] = [
    {
        "name": "New Taipei: Su Chiao-hui",
        "event_slug": "new-taipei-mayor-election-winner-20260813125857200",
        "candidate": "Su Chiao-hui",
        "avg_price": 0.66,
        "shares": 7.6,
    },
    {
        "name": "Taichung: Johnny Chiang",
        "event_slug": "taichung-mayor-election-winner-20260813125857400",
        "candidate": "Johnny Chiang",
        "avg_price": 0.76,
        "shares": 6.6,
    },
    {
        "name": "Taipei: Chiang Wan-an",
        "event_slug": "taipei-mayor-election-winner-20260813125857100",
        "candidate": "Chiang Wan-an",
        "avg_price": 0.58,
        "shares": 8.6,
    },
    {
        "name": "Kaohsiung: Ko Chih-en",
        "event_slug": "kaohsiung-mayor-election-winner-20260813125857600",
        "candidate": "Ko Chih-en",
        "avg_price": 0.187,
        "shares": 5.3,
    },
    # 以后买新盘，按这个格式加在这里：
    # {
    #     "name": "显示名称",
    #     "event_slug": "从 Polymarket 网址复制的 slug",
    #     "candidate": "候选人名字或温度数字等关键词",
    #     "avg_price": 0.50,   # 你的买入均价
    #     "shares": 10.0,      # 你买的份数
    # },
]

ALERT_THRESHOLD = 10.0   # 异动提醒阈值（百分点）


def get_event_markets(event_slug: str) -> list:
    try:
        resp = requests.get(
            f"{GAMMA_API}/events",
            params={"slug": event_slug},
            timeout=15
        )
        resp.raise_for_status()
        events = resp.json()
        if not events:
            return []
        return events[0].get("markets", [])
    except Exception as e:
        print(f"  [错误] 获取事件失败: {e}")
        return []


def get_yes_price(event_slug: str, candidate: str) -> Optional[float]:
    markets = get_event_markets(event_slug)
    for m in markets:
        question = m.get("question", "").lower()
        title = m.get("groupItemTitle", "").lower()
        if candidate.lower() in question or candidate.lower() in title:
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
                print(f"  [错误] 解析价格失败: {e}")
                return None
    return None


def check_positions():
    print("=" * 70)
    print(f"Polymarket 持仓监控  |  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    alerts = []
    total_cost = 0.0
    total_value = 0.0

    for pos in POSITIONS:
        print(f"\n{pos['name']}")
        current = get_yes_price(pos["event_slug"], pos["candidate"])

        if current is None:
            print("  无法获取价格")
            continue

        cost = pos["avg_price"] * pos["shares"]
        value = current * pos["shares"]
        pnl = value - cost
        pnl_pct = (pnl / cost * 100) if cost else 0
        change_pts = (current - pos["avg_price"]) * 100

        total_cost += cost
        total_value += value

        print(f"  成本: {pos['avg_price']:.2f}¢  →  当前: {current:.2f}¢")
        print(f"  份数: {pos['shares']}  盈亏: ${pnl:.2f} ({pnl_pct:+.1f}%)")

        if abs(change_pts) >= ALERT_THRESHOLD:
            alerts.append(
                f"⚠️ 异动: {pos['name']}  价格变动 {change_pts:+.1f} 个百分点"
            )

    print("\n" + "=" * 70)
    print(f"总成本: ${total_cost:.2f}  |  当前总值: ${total_value:.2f}  |  总盈亏: ${total_value - total_cost:.2f}")
    print("-" * 70)

    if alerts:
        print("【异动提醒】")
        for a in alerts:
            print(a)
    else:
        print(f"暂无显著异动（≥{ALERT_THRESHOLD} 个百分点）")
    print("=" * 70)


if __name__ == "__main__":
    check_positions(){
    "name": "深圳最高气温",
    "event_slug": "highest-temperature-in-shenzhen-on-november-28-2026",
    "candidate": "32",          # 你买的那个温度
    "avg_price": 0.42,
    "shares": 2.4,
},
