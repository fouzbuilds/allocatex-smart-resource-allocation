"""Inventory view over relief centers + low-stock detection."""

from ..config import LOW_STOCK_THRESHOLDS
from .relief_center import ITEMS, ReliefCenterRepo


def low_inventory(conn):
    out = []
    for center in ReliefCenterRepo.all(conn):
        for item in ITEMS:
            if center[item] < LOW_STOCK_THRESHOLDS[item]:
                out.append({"center": center["name"], "item": item,
                            "quantity": center[item]})
    return out


def inventory_snapshot(conn):
    return {"centers": ReliefCenterRepo.all(conn), "low_inventory": low_inventory(conn)}
