from __future__ import annotations

import inspect
from typing import get_type_hints

import pytest

from inventory import (
    Inventory,
    InventoryError,
    Item,
    ItemNotFoundError,
    ValidationError,
)


def populated() -> Inventory:
    inventory = Inventory()
    inventory.add_item(" USB-C ", "USB-C Cable", 1299, 10)
    inventory.add_item("mouse", "Wireless Mouse", 2499, 5)
    inventory.add_item("stand", "Laptop Stand", 3999, 0)
    return inventory


def test_add_and_get_normalize_sku_and_preserve_name() -> None:
    inventory = Inventory()
    item = inventory.add_item("  AbC ", "  Widget  ", 125, 4)
    assert item == Item("abc", "Widget", 125, 4)
    assert inventory.get_item("ABC") is item


def test_duplicate_sku_is_case_insensitive_and_non_mutating() -> None:
    inventory = populated()
    with pytest.raises(ValidationError):
        inventory.add_item("USB-C", "Duplicate", 1, 1)
    assert len(inventory.list_items()) == 3


@pytest.mark.parametrize(
    ("name", "price", "quantity"),
    [("", 1, 1), ("ok", -1, 1), ("ok", 1, -1), ("ok", True, 1), ("ok", 1, True)],
)
def test_add_rejects_invalid_values(name: str, price: int, quantity: int) -> None:
    with pytest.raises(ValidationError):
        Inventory().add_item("sku", name, price, quantity)


def test_missing_sku_raises_specific_key_error() -> None:
    with pytest.raises(ItemNotFoundError):
        populated().get_item("missing")
    assert issubclass(ItemNotFoundError, KeyError)
    assert issubclass(ItemNotFoundError, InventoryError)


def test_available_stock_and_reservation_boundaries() -> None:
    inventory = populated()
    reserved = inventory.reserve("usb-c", 10)
    assert reserved.reserved == 10
    assert reserved.available == 0
    with pytest.raises(ValidationError):
        inventory.reserve("usb-c", 1)
    assert inventory.get_item("usb-c").reserved == 10


def test_release_and_restock() -> None:
    inventory = populated()
    inventory.reserve("mouse", 3)
    assert inventory.release("MOUSE", 2).available == 4
    assert inventory.restock("mouse", 5).available == 9
    with pytest.raises(ValidationError):
        inventory.release("mouse", 2)


@pytest.mark.parametrize("quantity", [0, -1, True, 1.5])
def test_stock_mutators_require_positive_integer(quantity: object) -> None:
    inventory = populated()
    with pytest.raises(ValidationError):
        inventory.reserve("mouse", quantity)  # type: ignore[arg-type]
    assert inventory.get_item("mouse").reserved == 0


def test_search_is_case_insensitive_and_matches_sku_or_name() -> None:
    inventory = populated()
    assert [item.sku for item in inventory.search("uSb")] == ["usb-c"]
    assert [item.sku for item in inventory.search("MOUSE")] == ["mouse"]
    assert [item.sku for item in inventory.search("  ")] == ["mouse", "stand", "usb-c"]


def test_list_filters_and_sorts_deterministically() -> None:
    inventory = populated()
    assert [x.sku for x in inventory.list_items(min_available=5)] == ["mouse", "usb-c"]
    assert [x.sku for x in inventory.list_items(sort_by="name")] == ["stand", "usb-c", "mouse"]
    assert [x.sku for x in inventory.list_items(sort_by="price")] == ["usb-c", "mouse", "stand"]
    assert [x.sku for x in inventory.list_items(sort_by="sku", descending=True)] == ["usb-c", "stand", "mouse"]
    with pytest.raises(ValidationError):
        inventory.list_items(sort_by="unknown")  # type: ignore[arg-type]


def test_remove_refuses_active_reservations() -> None:
    inventory = populated()
    inventory.reserve("mouse", 1)
    with pytest.raises(ValidationError):
        inventory.remove_item("mouse")
    assert inventory.get_item("mouse").reserved == 1
    assert inventory.remove_item("stand").sku == "stand"
    with pytest.raises(ItemNotFoundError):
        inventory.get_item("stand")


def test_round_trip_serialization_includes_reservations() -> None:
    inventory = populated()
    inventory.reserve("usb-c", 4)
    restored = Inventory.from_dict(inventory.to_dict())
    assert restored.to_dict() == inventory.to_dict()
    assert restored.get_item("usb-c").available == 6


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"items": "not-a-list"},
        {"items": [{"sku": "x"}]},
        {"items": [{"sku": "x", "name": "X", "price_cents": 1, "on_hand": 2, "reserved": 3}]},
        {"items": [{"sku": "x", "name": "X", "price_cents": -1, "on_hand": 2, "reserved": 0}]},
    ],
)
def test_from_dict_rejects_invalid_payload(payload: dict[str, object]) -> None:
    with pytest.raises(ValidationError):
        Inventory.from_dict(payload)  # type: ignore[arg-type]


def test_item_is_immutable_and_slotted() -> None:
    item = Item("x", "X", 1, 2)
    with pytest.raises((AttributeError, TypeError)):
        item.name = "changed"  # type: ignore[misc]
    assert not hasattr(item, "__dict__")


def test_public_api_has_type_annotations() -> None:
    for method in (
        Inventory.add_item,
        Inventory.get_item,
        Inventory.list_items,
        Inventory.search,
        Inventory.reserve,
        Inventory.release,
        Inventory.restock,
        Inventory.remove_item,
        Inventory.to_dict,
        Inventory.from_dict,
    ):
        hints = get_type_hints(method)
        assert hints, f"{method.__qualname__} must have type annotations"
        assert "return" in hints
        assert inspect.signature(method).return_annotation is not inspect.Signature.empty
