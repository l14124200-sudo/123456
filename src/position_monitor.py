"""
Polymarket 自动持仓监控
通过钱包地址自动读取所有持仓，无需手动维护列表
使用公开 Data API，无需认证
"""

import requests
import json
from typing import Optional, List, Dict
from datetime import datetime

# ============================================================
# 你的钱包地址（只读查询）
# ============================================================
WALLET_ADDRESS = "0xbec9943D55657abdD8F1C1C76F28B16e36a37fd8"

DATA_API = "https://data-api.polymarket.com"
ALERT_THRESHOLD = 10.0  # 异动阈值（百分点）


def get_positions(wallet: str) -> List[Dict]:
    """通过钱包地址获取所有持仓"""
    try:
        resp = requests.get(
            f"{DATA_API}/v2/positions",
            params={"user": wallet, "limit": 50, "status": "OPEN"},
            timeout=15
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("data", [])
    except Exception as e:
        print(f"[错误] 获取持仓失败: {e}")
        return []


def check_positions():
    print("=" * 70)
    print(f"Polymarket 持仓监控  |  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    positions = get_positions(WALLET_ADDRESS)
    if not positions:
        print("未找到持仓")
        return

    alerts = []
    total_cost = 0.0
    total_value = 0.0

    for p in positions:
        title = p.get("title", "")[:60]
        outcome = p.get("outcome", "")
        size = p.get("current_size", 0)
        avg = p.get("avg_price", 0)
        cur = p.get("current_price", 0)
        pnl = p.get("unrealized_pnl", 0)
        cost = p.get("entry_cost_usdc", 0)
        value = p.get("current_value", 0)

        total_cost += cost
        total_value += value

        change_pts = (cur - avg) * 100 if avg else 0

        print(f"\n{title}")
        print(f"  {outcome} | 份数: {size:.1f}")
        print(f"  成本: {avg:.2f}¢  →  当前: {cur:.2f}¢")
        print(f"  盈亏: ${pnl:.2f}")

        if abs(change_pts) >= ALERT_THRESHOLD:
            alerts.append(
                f"⚠️ 异动: {title}  价格变动 {change_pts:+.1f} 个百分点"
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
    check_positions()
