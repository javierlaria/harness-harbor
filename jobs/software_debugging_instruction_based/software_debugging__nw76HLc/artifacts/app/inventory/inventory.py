# A typed, in-memory inventory with validation and serialization.

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Literal, TypeGuard


class InventoryError(Exception):
    """Base class for inventory errors."""


class ValidationError(InventoryError, ValueError):
    """Raised when an item or operation contains invalid data."""


class ItemNotFoundError(InventoryError, KeyError):
    """Raised when a SKU is not present."""


def _is_integer(value: object) -> TypeGuard[int]:
    """Return whether *value* is an integer and not a boolean."""
    return isinstance(value, int) and not isinstance(value, bool)


@dataclass(frozen=True, slots=True)
class Item:
    """An inventory item. ``available`` is on-hand stock minus reserved stock."""

    sku: str
    name: str
    price_cents: int
    on_hand: int
    reserved: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.sku, str):
            raise ValidationError("SKU must be a non-empty string")
        sku = self.sku.strip().casefold()
        if not sku:
            raise ValidationError("SKU must be a non-empty string")
        object.__setattr__(self, "sku", sku)

        if not isinstance(self.name, str):
            raise ValidationError("name must be a non-empty string")
        name = self.name.strip()
        if not name:
            raise ValidationError("name must be a non-empty string")
        object.__setattr__(self, "name", name)

        if not _is_integer(self.price_cents) or self.price_cents < 0:
            raise ValidationError("price_cents must be a non-negative integer")
        if not _is_integer(self.on_hand) or self.on_hand < 0:
            raise ValidationError("on_hand must be a non-negative integer")
        if not _is_integer(self.reserved) or self.reserved < 0:
            raise ValidationError("reserved must be a non-negative integer")
        if self.reserved > self.on_hand:
            raise ValidationError("reserved must not exceed on_hand")

    @property
    def available(self) -> int:
        """Return the quantity that can still be reserved."""
        return self.on_hand - self.reserved


class Inventory:
    """
    Manage items keyed by normalized SKU.

    SKUs are normalized by trimming surrounding whitespace and case folding.
    Display names preserve their original casing, while surrounding whitespace
    is removed.
    """

    def __init__(self) -> None:
        self._items: dict[str, Item] = {}

    @staticmethod
    def _normalize_sku(sku: str) -> str:
        if not isinstance(sku, str):
            raise ValidationError("SKU must be a non-empty string")
        key = sku.strip().casefold()
        if not key:
            raise ValidationError("SKU must be a non-empty string")
        return key

    @staticmethod
    def _validate_item(name: str, price_cents: int, quantity: int) -> None:
        if not isinstance(name, str):
            raise ValidationError("name must be a non-empty string")
        if not name.strip():
            raise ValidationError("name must be a non-empty string")
        if not _is_integer(price_cents) or price_cents < 0:
            raise ValidationError("price_cents must be a non-negative integer")
        if not _is_integer(quantity) or quantity < 0:
            raise ValidationError("quantity must be a non-negative integer")

    def add_item(self, sku: str, name: str, price_cents: int, quantity: int) -> Item:
        """Create an item; duplicate normalized SKUs are rejected."""
        key = self._normalize_sku(sku)
        self._validate_item(name, price_cents, quantity)
        if key in self._items:
            raise ValidationError(f"SKU already exists: {sku}")
        item = Item(key, name, price_cents, quantity)
        self._items[key] = item
        return item

    def get_item(self, sku: str) -> Item:
        """Return an item by normalized SKU."""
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
        if not _is_integer(min_available) or min_available < 0:
            raise ValidationError("min_available must be a non-negative integer")
        if not isinstance(sort_by, str) or sort_by not in ("sku", "name", "price"):
            raise ValidationError("sort_by must be 'sku', 'name', or 'price'")
        if not isinstance(descending, bool):
            raise ValidationError("descending must be a boolean")

        if sort_by == "sku":
            key_function = lambda item: item.sku  # noqa: E731
        elif sort_by == "name":
            key_function = lambda item: (item.name, item.sku)  # noqa: E731
        else:
            key_function = lambda item: (item.price_cents, item.sku)  # noqa: E731

        selected = (
            item for item in self._items.values()
            if item.available >= min_available
        )
        return sorted(selected, key=key_function, reverse=descending)

    def search(self, query: str) -> list[Item]:
        """Search SKU and name using a case-insensitive substring match."""
        if not isinstance(query, str):
            raise ValidationError("query must be a string")
        needle = query.strip().casefold()
        if not needle:
            return self.list_items()
        return sorted(
            (
                item for item in self._items.values()
                if needle in item.sku.casefold()
                or needle in item.name.casefold()
            ),
            key=lambda item: item.sku,
        )

    def reserve(self, sku: str, quantity: int) -> Item:
        """Reserve positive stock without allowing availability to become negative."""
        key = self._normalize_sku(sku)
        if not _is_integer(quantity) or quantity <= 0:
            raise ValidationError("reservation quantity must be a positive integer")
        item = self.get_item(key)
        if quantity > item.available:
            raise ValidationError("insufficient available stock")
        updated = Item(
            item.sku,
            item.name,
            item.price_cents,
            item.on_hand,
            item.reserved + quantity,
        )
        self._items[key] = updated
        return updated

    def release(self, sku: str, quantity: int) -> Item:
        """Release a positive quantity of previously reserved stock."""
        key = self._normalize_sku(sku)
        if not _is_integer(quantity) or quantity <= 0:
            raise ValidationError("release quantity must be a positive integer")
        item = self.get_item(key)
        if quantity > item.reserved:
            raise ValidationError("cannot release more than the reserved quantity")
        updated = Item(
            item.sku,
            item.name,
            item.price_cents,
            item.on_hand,
            item.reserved - quantity,
        )
        self._items[key] = updated
        return updated

    def restock(self, sku: str, quantity: int) -> Item:
        """Increase on-hand stock by a positive integer quantity."""
        key = self._normalize_sku(sku)
        if not _is_integer(quantity) or quantity <= 0:
            raise ValidationError("restock quantity must be a positive integer")
        item = self.get_item(key)
        updated = Item(
            item.sku,
            item.name,
            item.price_cents,
            item.on_hand + quantity,
            item.reserved,
        )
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
        if not rows:
            raise ValidationError("'items' must not be empty")

        items: list[Item] = []
        seen: set[str] = set()
        for row in rows:
            if not isinstance(row, dict) or set(row) != {
                "sku", "name", "price_cents", "on_hand", "reserved"
            }:
                raise ValidationError("each item must contain the complete item schema")
            item = Item(
                row["sku"],
                row["name"],
                row["price_cents"],
                row["on_hand"],
                row["reserved"],
            )
            if item.sku in seen:
                raise ValidationError(f"SKU already exists: {item.sku}")
            seen.add(item.sku)
            items.append(item)

        inventory = cls()
        inventory._items = {item.sku: item for item in items}
        return inventory
