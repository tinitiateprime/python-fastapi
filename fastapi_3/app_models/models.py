from sqlalchemy import Column, DateTime, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from database import Base


class Customer(Base):
    __tablename__ = "customers"

    customer_id = Column(Integer, primary_key=True, index=True)
    first_name  = Column(String(50), nullable=False)
    last_name   = Column(String(50), nullable=False)
    email       = Column(String(100), unique=True, nullable=False)
    phone       = Column(String(20))
    created_at  = Column(DateTime(timezone=True), server_default=func.now())

    loans = relationship("Loan", back_populates="customer")


class Loan(Base):
    __tablename__ = "loans"

    loan_id       = Column(Integer, primary_key=True, index=True)
    customer_id   = Column(Integer, ForeignKey("customers.customer_id"))
    loan_amount   = Column(Numeric(12, 2), nullable=False)
    interest_rate = Column(Numeric(5, 2), nullable=False)
    term_months   = Column(Integer, nullable=False)
    status        = Column(String(20), default="pending")
    applied_at    = Column(DateTime(timezone=True), server_default=func.now())

    customer = relationship("Customer", back_populates="loans")
