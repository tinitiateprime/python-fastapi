from sqlalchemy.orm import Session

from app_models.models import Customer, Loan
from app_models.schemas import CustomerCreate, LoanCreate


def get_customers(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Customer).offset(skip).limit(limit).all()


def get_customer(db: Session, customer_id: int):
    return db.query(Customer).filter(Customer.customer_id == customer_id).first()


def create_customer(db: Session, customer: CustomerCreate):
    db_customer = Customer(**customer.model_dump())
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer


def update_customer(db: Session, customer_id: int, customer: CustomerCreate):
    db_customer = get_customer(db, customer_id)
    if db_customer:
        for key, value in customer.model_dump().items():
            setattr(db_customer, key, value)
        db.commit()
        db.refresh(db_customer)
    return db_customer


def delete_customer(db: Session, customer_id: int):
    db_customer = get_customer(db, customer_id)
    if db_customer:
        db.delete(db_customer)
        db.commit()
    return db_customer


def get_loans(db: Session, skip: int = 0, limit: int = 100):
    return db.query(Loan).offset(skip).limit(limit).all()


def get_loans_by_customer(db: Session, customer_id: int):
    return db.query(Loan).filter(Loan.customer_id == customer_id).all()


def create_loan(db: Session, loan: LoanCreate):
    db_loan = Loan(**loan.model_dump())
    db.add(db_loan)
    db.commit()
    db.refresh(db_loan)
    return db_loan


def delete_loan(db: Session, loan_id: int):
    db_loan = db.query(Loan).filter(Loan.loan_id == loan_id).first()
    if db_loan:
        db.delete(db_loan)
        db.commit()
    return db_loan
