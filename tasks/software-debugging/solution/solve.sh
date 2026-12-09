#!/usr/bin/env bash
set -euo pipefail

cat > /workspace//inventory.py <<'PY'
"""A typed, in-memory inventory with validation and serialization."""
from __future__ import annotations
from dataclasses import asdict, dataclass
from typing import Any, Literal

class InventoryError(Exception):
    """Base exception for inventory operations."""

class ValidationError(InventoryError, ValueError):
    """Raised when an item or operation contains invalid data."""

class ItemNotFoundError(InventoryError, KeyError):
    """Raised when an SKU is not present."""

@dataclass(frozen=True, slots=True)
class Item:
    """An inventory item."""
    sku: str
    name: str
    price_cents: int
    on_hand: int
    reserved: int = 0

    @property
    def available(self) -> int:
        return self.on_hand - self.reserved

class Inventory:
    """Manage validated inventory items keyed by normalized SKU."""
    def __init__(self) -> None:
        self._items: dict[str, Item] = {}

    @staticmethod
    def _normalize_sku(sku: str) -> str:
        if not isinstance(sku, str) or not sku.strip():
            raise ValidationError("SKU must be a non-empty string")
        return sku.strip().casefold()

    @staticmethod
    def _validate_item(name: str, price_cents: int, quantity: int) -> None:
        if not isinstance(name, str) or not name.strip():
            raise ValidationError("name must be a non-empty string")
        if isinstance(price_cents, bool) or not isinstance(price_cents, int) or price_cents < 0:
            raise ValidationError("price_cents must be a non-negative integer")
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
            raise ValidationError("quantity must be a non-negative integer")

    def add_item(self, sku: str, name: str, price_cents: int, quantity: int) -> Item:
        key = self._normalize_sku(sku)
        self._validate_item(name, price_cents, quantity)
        if key in self._items:
            raise ValidationError(f"SKU already exists: {sku}")
        item = Item(key, name.strip(), price_cents, quantity)
        self._items[key] = item
        return item

    def get_item(self, sku: str) -> Item:
        key = self._normalize_sku(sku)
        try:
            return self._items[key]
        except KeyError:
            raise ItemNotFoundError(sku) from None

    def list_items(self, *, min_available: int = 0, sort_by: Literal["sku", "name", "price"] = "sku", descending: bool = False) -> list[Item]:
        if isinstance(min_available, bool) or not isinstance(min_available, int) or min_available < 0:
            raise ValidationError("min_available must be a non-negative integer")
        if sort_by not in ("sku", "name", "price"):
            raise ValidationError("invalid sort_by")
        keys = {"sku": lambda x: x.sku, "name": lambda x: (x.name.casefold(), x.sku), "price": lambda x: (x.price_cents, x.sku)}
        return sorted((x for x in self._items.values() if x.available >= min_available), key=keys[sort_by], reverse=descending)

    def search(self, query: str) -> list[Item]:
        if not isinstance(query, str):
            raise ValidationError("query must be a string")
        needle = query.strip().casefold()
        if not needle:
            return self.list_items()
        return sorted((x for x in self._items.values() if needle in x.sku.casefold() or needle in x.name.casefold()), key=lambda x: x.sku)

    def reserve(self, sku: str, quantity: int) -> Item:
        key = self._normalize_sku(sku)
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValidationError("quantity must be positive")
        item = self.get_item(key)
        if quantity > item.available:
            raise ValidationError("insufficient available stock")
        updated = Item(item.sku, item.name, item.price_cents, item.on_hand, item.reserved + quantity)
        self._items[key] = updated
        return updated

    def release(self, sku: str, quantity: int) -> Item:
        key = self._normalize_sku(sku)
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValidationError("quantity must be positive")
        item = self.get_item(key)
        if quantity > item.reserved:
            raise ValidationError("cannot release more than reserved")
        updated = Item(item.sku, item.name, item.price_cents, item.on_hand, item.reserved - quantity)
        self._items[key] = updated
        return updated

    def restock(self, sku: str, quantity: int) -> Item:
        key = self._normalize_sku(sku)
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValidationError("quantity must be positive")
        item = self.get_item(key)
        updated = Item(item.sku, item.name, item.price_cents, item.on_hand + quantity, item.reserved)
        self._items[key] = updated
        return updated

    def remove_item(self, sku: str) -> Item:
        key = self._normalize_sku(sku)
        item = self.get_item(key)
        if item.reserved:
            raise ValidationError("cannot remove an item with active reservations")
        del self._items[key]
        return item

    def to_dict(self) -> dict[str, Any]:
        return {"items": [asdict(x) for x in self.list_items()]}

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> Inventory:
        if not isinstance(payload, dict) or set(payload) != {"items"} or not isinstance(payload["items"], list):
            raise ValidationError("invalid inventory payload")
        inventory = cls()
        for row in payload["items"]:
            if not isinstance(row, dict) or set(row) != {"sku", "name", "price_cents", "on_hand", "reserved"}:
                raise ValidationError("invalid item schema")
            item = inventory.add_item(row["sku"], row["name"], row["price_cents"], row["on_hand"])
            reserved = row["reserved"]
            if isinstance(reserved, bool) or not isinstance(reserved, int) or not 0 <= reserved <= item.on_hand:
                raise ValidationError("invalid reserved quantity")
            if reserved:
                inventory._items[item.sku] = Item(item.sku, item.name, item.price_cents, item.on_hand, reserved)
        return inventory
PY
