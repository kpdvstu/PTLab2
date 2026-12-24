"""Накопительная скидка: чем больше покупок, тем больше процент."""
from typing import NamedTuple


class Tier(NamedTuple):
    purchases: int  # сколько покупок нужно совершить
    percent: int    # какую скидку это даёт


TIERS = (
    Tier(purchases=3, percent=5),
    Tier(purchases=6, percent=10),
    Tier(purchases=10, percent=15),
)


def discount_for(purchases: int) -> int:
    """Скидка в процентах для покупателя с таким числом покупок."""
    return max(
        (tier.percent for tier in TIERS if purchases >= tier.purchases),
        default=0,
    )


def next_tier(purchases: int) -> Tier | None:
    """Ближайшая ещё не достигнутая ступень; None, если пройдены все."""
    return next((tier for tier in TIERS if tier.purchases > purchases), None)


def apply_discount(price: int, percent: int) -> int:
    """Цена со скидкой, округлённая до целого рубля (0,5 — вверх)."""
    return (price * (100 - percent) + 50) // 100
