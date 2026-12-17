#!/usr/bin/env bash
set -euo pipefail

cat > /app/inventory/inventory.py <<'PY'
# A typed, in-memory inventory with validation and serialization.

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Literal


class InventoryError(Exception):
    """Base exception for inventory operations."""
    

class ValidationError(InventoryError, ValueError):
    """Raised when an item or operation contains invalid data."""


class ItemNotFoundError(InventoryError, KeyError):
    """Raised when an SKU is not present."""


@dataclass(frozen=True, slots=True) # unmutable, slotted
class Item:
    """An inventory item. ``available`` is on-hand stock minus reserved stock."""

    sku: str # stock keeping unit or item identifier
    name: str # name
    price_cents: int # cent price
    on_hand: int # number in hand
    reserved: int = 0 # number in stock

    @property
    def available(self) -> int:
        """Return the quantity that can still be reserved."""
        return self.on_hand - self.reserved


class Inventory:
    """
    Manage items keyed by SKU.

    All public mutators validate before changing state. SKU keys are normalized
    by trimming whitespace, while display names preserve their original casing.
    """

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
        """Create an item; duplicate normalized SKUs are rejected."""
        key = self._normalize_sku(sku)
        self._validate_item(name, price_cents, quantity)
        if key in self._items:
            raise ValidationError(f"SKU already exists: {sku}")
        item = Item(key, name.strip(), price_cents, quantity)
        self._items[key] = item
        return item

    def get_item(self, sku: str) -> Item:
        """Return an item by case-insensitive SKU."""
        key = self._normalize_sku(sku)
        try:
            return self._items[key]
        except KeyError:
            raise ItemNotFoundError(sku) from None

    def list_items(
        self,
        *,
        min_available: int = 0,
        sort_by: Literal["sku", "name", "price"] = "sku",
        descending: bool = False,
    ) -> list[Item]:
        """List items meeting the availability threshold in deterministic order."""
        if isinstance(min_available, bool) or not isinstance(min_available, int) or min_available < 0:
            raise ValidationError("min_available must be a non-negative integer")
        if sort_by not in ("sku", "name", "price"):
            raise ValidationError("sort_by must be 'sku', 'name', or 'price'")
        key_functions = {
            "sku": lambda item: item.sku,
            "name": lambda item: (item.name.casefold(), item.sku),
            "price": lambda item: (item.price_cents, item.sku),
        }
        selected = (item for item in self._items.values() if item.available >= min_available)
        return sorted(selected, key=key_functions[sort_by], reverse=descending)

    def search(self, query: str) -> list[Item]:
        """Search SKU and name using a case-insensitive substring match."""
        if not isinstance(query, str):
            raise ValidationError("query must be a string")
        needle = query.strip().casefold()
        if not needle:
            return self.list_items()
        return sorted(
            (item for item in self._items.values()
             if needle in item.sku.casefold() or needle in item.name.casefold()),
            key=lambda item: item.sku,
        )

    def reserve(self, sku: str, quantity: int) -> Item:
        """Reserve positive stock without allowing availability to become negative."""
        key = self._normalize_sku(sku)
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValidationError("reservation quantity must be a positive integer")
        item = self.get_item(key)
        if quantity > item.available:
            raise ValidationError("insufficient available stock")
        updated = Item(item.sku, item.name, item.price_cents, item.on_hand, item.reserved + quantity)
        self._items[key] = updated
        return updated

    def release(self, sku: str, quantity: int) -> Item:
        """Release a positive quantity of previously reserved stock."""
        key = self._normalize_sku(sku)
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValidationError("release quantity must be a positive integer")
        item = self.get_item(key)
        if quantity > item.reserved:
            raise ValidationError("cannot release more than the reserved quantity")
        updated = Item(item.sku, item.name, item.price_cents, item.on_hand, item.reserved - quantity)
        self._items[key] = updated
        return updated

    def restock(self, sku: str, quantity: int) -> Item:
        """Increase on-hand stock by a positive integer quantity."""
        key = self._normalize_sku(sku)
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
            raise ValidationError("restock quantity must be a positive integer")
        item = self.get_item(key)
        updated = Item(item.sku, item.name, item.price_cents, item.on_hand + quantity, item.reserved)
        self._items[key] = updated
        return updated

    def remove_item(self, sku: str) -> Item:
        """Remove and return an item, but never discard outstanding reservations."""
        key = self._normalize_sku(sku)
        item = self.get_item(key)
        if item.reserved:
            raise ValidationError("cannot remove an item with active reservations")
        del self._items[key]
        return item

    def to_dict(self) -> dict[str, Any]:
        """Serialize inventory into a JSON-compatible mapping."""
        return {"items": [asdict(item) for item in self.list_items()]}

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> Inventory:
        """Build a validated inventory from :meth:`to_dict` output."""
        if not isinstance(payload, dict) or set(payload) != {"items"}:
            raise ValidationError("payload must contain exactly an 'items' key")
        rows = payload["items"]
        if not isinstance(rows, list):
            raise ValidationError("'items' must be a list")
        inventory = cls()
        for row in rows:
            if not isinstance(row, dict) or set(row) != {"sku", "name", "price_cents", "on_hand", "reserved"}:
                raise ValidationError("each item must contain the complete item schema")
            item = inventory.add_item(row["sku"], row["name"], row["price_cents"], row["on_hand"])
            reserved = row["reserved"]
            if isinstance(reserved, bool) or not isinstance(reserved, int) or not 0 <= reserved <= item.on_hand:
                raise ValidationError("reserved must be between zero and on_hand")
            if reserved:
                inventory._items[item.sku] = Item(item.sku, item.name, item.price_cents, item.on_hand, reserved)
        return inventory

PY