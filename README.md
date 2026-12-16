# Inventory Stock Tracker

A desktop inventory management application built with Python and Tkinter.

## Features
- Dashboard with product count, total units, and low-stock alerts
- Nested warehouse structure: `aisle -> bin -> item ID -> item details`
- Add, edit, delete, and search inventory items
- Add/remove stock with quantity validation
- Configurable minimum stock thresholds and automatic warnings
- Automatic JSON persistence in `data/inventory.json`
- No third-party Python packages required

## Requirements
- Python 3.9 or newer
- Tkinter (included with most standard Python installations)

## Run
From this folder:

```bash
python main.py
```

On some Linux distributions, Tkinter may need to be installed separately (for example, `python3-tk`).

## Data structure

```python
inventory = {
    "Aisle A": {
        "Bin 01": {
            "ITM-1001": {
                "name": "Wireless Mouse",
                "quantity": 24,
                "threshold": 10
            }
        }
    }
}
```

The application creates `data/inventory.json` automatically and saves changes after each operation.
