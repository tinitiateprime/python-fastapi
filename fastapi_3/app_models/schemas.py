from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class LoanBase(BaseModel):
    loan_amount: float
    interest_rate: float
    term_months: int
    status: str = "pending"


class LoanCreate(LoanBase):
    customer_id: int


class LoanResponse(LoanBase):
    loan_id: int
    customer_id: int
    applied_at: datetime

    model_config = {"from_attributes": True}


class CustomerBase(BaseModel):
    first_name: str
    last_name: str
    email: str
    phone: Optional[str] = None


class CustomerCreate(CustomerBase):
    pass


class CustomerResponse(CustomerBase):
    customer_id: int
    created_at: datetime
    loans: List[LoanResponse] = []

    model_config = {"from_attributes": True}
