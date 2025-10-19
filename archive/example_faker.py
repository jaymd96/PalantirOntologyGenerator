# Auto-generated Pydantic models with Faker factories
from pydantic import BaseModel, Field
from typing import Optional, List, Union, Any, Dict
from faker import Faker

fake = Faker()

class Items(BaseModel):
    category: str
    description: str
    quantity: Union[float, int]
    unit_price: float

    @classmethod
    def generate_fake(cls, **overrides) -> 'Items':
        """Generate a fake instance with optional field overrides"""
        data = {
            'category': fake.pystr(),
            'description': fake.pystr(),
            'quantity': fake.pyfloat(),
            'unit_price': fake.pyfloat(),
        }
        data.update(overrides)
        return cls(**data)

class Root(BaseModel):
    created_at: str
    estimate_id: str
    items: List[Dict[str, Any]]
    total_cost: float
    vehicle: Dict[str, Any]

    @classmethod
    def generate_fake(cls, **overrides) -> 'Root':
        """Generate a fake instance with optional field overrides"""
        data = {
            'created_at': fake.pystr(),
            'estimate_id': fake.pystr(),
            'items': [fake.pydict() for _ in range(fake.pyint(min_value=1, max_value=5))],
            'total_cost': fake.pyfloat(),
            'vehicle': fake.pydict(),
        }
        data.update(overrides)
        return cls(**data)

class Vehicle(BaseModel):
    make: str
    model: str
    vin: str
    year: int

    @classmethod
    def generate_fake(cls, **overrides) -> 'Vehicle':
        """Generate a fake instance with optional field overrides"""
        data = {
            'make': fake.pystr(),
            'model': fake.pystr(),
            'vin': fake.pystr(),
            'year': fake.pyint(),
        }
        data.update(overrides)
        return cls(**data)
