# Auto-generated TypedDict definitions
from typing import TypedDict, List, Optional, Union, Any

class Items(TypedDict, total=False):
    category: str  # Required (100%)
    description: str  # Required (100%)
    quantity: Union[float, int]  # Required (100%)
    unit_price: float  # Required (100%)

class Root(TypedDict, total=False):
    created_at: str  # Required (100%)
    estimate_id: str  # Required (100%)
    items: List[dict]  # Required (100%)
    total_cost: float  # Required (100%)
    vehicle: dict  # Required (100%)

class Vehicle(TypedDict, total=False):
    make: str  # Required (100%)
    model: str  # Required (100%)
    vin: str  # Required (100%)
    year: int  # Required (100%)


# Pattern Statistics:
# Total patterns: 3
# Merge threshold: 0.7
# Optional threshold: 0.8
# - Items: 2 occurrences, 4 fields
# - Root: 1 occurrences, 5 fields
# - Vehicle: 1 occurrences, 4 fields