"""Input contract for an imported maintenance work order."""
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field, model_validator

class WorkOrder(BaseModel):
    id: str = Field(min_length=1, max_length=80)
    property_id: str = Field(min_length=1, max_length=80)
    category: Literal['HVAC', 'Plumbing', 'Electrical', 'Appliances', 'Other']
    priority: Literal['urgent', 'normal']
    status: Literal['open', 'closed']
    created_at: datetime
    closed_at: datetime | None = None
    cost: float = Field(ge=0, allow_inf_nan=False)

    @model_validator(mode='after')
    def check_dates(self):
        if self.created_at.utcoffset() is None or (self.closed_at and self.closed_at.utcoffset() is None):
            raise ValueError('timestamps require timezone offsets')
        if (self.status == 'closed') != (self.closed_at is not None):
            raise ValueError('closed_at must match status')
        if self.closed_at and self.closed_at < self.created_at:
            raise ValueError('closure precedes creation')
        return self
