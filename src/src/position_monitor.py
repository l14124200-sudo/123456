"""
Polymarket 持仓监控
用于搞钱养家项目 - 监控重点持仓异动
"""

import time
from typing import Dict, List, Optional
from dataclasses import dataclass

@dataclass
class Position:
    market: str
    outcome: str
    shares: float
    avg_price: float
    current_price: Optional[float] = None
    
    @property
    def cost(self) -> float:
        return self.shares * self.avg_price
    
    @property
    def value(self) -> Optional[float]:
        if self.current_price is None:
            return None
        return self.shares * self.current_price
    
    @property
    def pnl(self) -> Optional[float]:
        if self.value is None:
            return None
        return self.value - self.cost
    
    @property
    def pnl_pct(self) -> Optional[float]:
        if self.cost == 0 or self.pnl is None:
            return None
        return (self.pnl / self.cost) * 100

# 当前持仓（根据你的下单记录）
POSITIONS: List[Position] = [
    Position("New Taipei: Su Chiao-hui", "Yes", 7.6, 0.66),
    Position("Taichung: Johnny Chiang", "Yes", 6.6, 0.76),
    Position("Taipei: Chiang Wan-an", "Yes", 8.6, 0.58),
    Position("Wuhan highest temp", "Yes", 4.0, 0.25),
    Position("Kaohsiung: Ko Chih-en", "Yes", 5.3, 0.187),
    Position("Shenzhen highest temp", "Yes", 2.4, 0.42),
]

def check_anomaly(old_price: float, new_price: float, threshold: float = 0.10) -> bool:
    """检查价格异动（默认 10 个百分点）"""
    return abs(new_price - old_price) >= threshold

def monitor_positions(positions: List[Position]) -> None:
    """监控持仓并报告异动"""
    print("=== Polymarket 持仓监控 ===")
    print(f"监控时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("-" * 50)
    
    total_cost = 0.0
    total_value = 0.0
    
    for pos in positions:
        total_cost += pos.cost
        if pos.value:
            total_value += pos.value
        
        print(f"市场: {pos.market}")
        print(f"  方向: {pos.outcome} | 份数: {pos.shares} | 均价: {pos.avg_price:.2f}")
        if pos.current_price:
            print(f"  当前价: {pos.current_price:.2f} | 盈亏: {pos.pnl:.2f} ({pos.pnl_pct:+.1f}%)")
        else:
            print("  当前价: 待获取")
        print()
    
    print("-" * 50)
    print(f"总成本: ${total_cost:.2f}")
    if total_value > 0:
        print(f"当前总值: ${total_value:.2f}")
        print(f"总盈亏: ${total_value - total_cost:.2f}")

def update_prices(positions: List[Position], prices: Dict[str, float]) -> List[str]:
    """更新价格并返回异动报告"""
    alerts = []
    for pos in positions:
        if pos.market in prices:
            new_price = prices[pos.market]
            if pos.current_price is not None and check_anomaly(pos.current_price, new_price):
                alerts.append(f"异动: {pos.market} 价格从 {pos.current_price:.2f} 变为 {new_price:.2f}")
            pos.current_price = new_price
    return alerts

if __name__ == "__main__":
    # 示例：模拟价格更新
    mock_prices = {
        "New Taipei: Su Chiao-hui": 0.685,
        "Taichung: Johnny Chiang": 0.755,
        "Taipei: Chiang Wan-an": 0.575,
        "Wuhan highest temp": 0.535,
        "Kaohsiung: Ko Chih-en": 0.215,
        "Shenzhen highest temp": 0.365,
    }
    
    alerts = update_prices(POSITIONS, mock_prices)
    monitor_positions(POSITIONS)
    
    if alerts:
        print("\n=== 异动提醒 ===")
        for alert in alerts:
            print(alert)
    else:
        print("\n暂无显著异动（≥10 个百分点）")
