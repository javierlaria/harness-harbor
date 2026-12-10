The starter code is a small, fully working inventory/catalogue service.

### Item adding

```python
from inventory import Inventory

inventory = Inventory()
inventory.add_item("cable", "USB-C cable", 12, 8) # Item(sku='cable', name='USB-C cable', price_cents=12, on_hand=8, reserved=0)
item = inventory.get_item("cable") # Item(sku='cable', name='USB-C cable', price_cents=12, on_hand=8, reserved=0)
assert item.name == "USB-C cable" # True
assert item.available == 8 # True
```


### Item lookup

```python
inventory.search("usb") # [Item(sku='cable', name='USB-C cable', price_cents=12, on_hand=8, reserved=0)]
inventory.search("USB") # [Item(sku='cable', name='USB-C cable', price_cents=12, on_hand=8, reserved=0)]
inventory.list_items(min_available=5) # [Item(sku='cable', name='USB-C cable', price_cents=12, on_hand=8, reserved=0)]
inventory.list_items(sort_by="name") # [Item(sku='cable', name='USB-C cable', price_cents=12, on_hand=8, reserved=0)]
```

### Item management

```python
inventory.reserve("cable", 3) # Item(sku='cable', name='USB-C cable', price_cents=12, on_hand=8, reserved=3)
inventory.restock("cable", 2) # Item(sku='cable', name='USB-C cable', price_cents=12, on_hand=10, reserved=3)
assert inventory.get_item("cable").available == 7 # True
```

### Import and export

```python
payload = inventory.to_dict()  # dict
copy = Inventory.from_dict(payload) # Inventory
assert copy.to_dict() == payload # True
```
