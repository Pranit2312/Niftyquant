from config import (
    MAX_POSITION_PER_STOCK,
    MAX_PORTFOLIO_EXPOSURE
)

from risk_engine.kelly_manager import estimate_kelly


def position_size(win_prob, current_portfolio_exposure):
    """
    Dynamic Kelly-based position sizing
    """

    # Dynamic Kelly estimated from historical trades
    dynamic_kelly = estimate_kelly()

    # Cap per stock
    size = min(dynamic_kelly, MAX_POSITION_PER_STOCK)

    # Portfolio exposure cap
    if current_portfolio_exposure + size > MAX_PORTFOLIO_EXPOSURE:
        size = max(0, MAX_PORTFOLIO_EXPOSURE - current_portfolio_exposure)

    return size