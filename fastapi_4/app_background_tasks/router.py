import time

from fastapi import APIRouter, BackgroundTasks
from pydantic import BaseModel

router = APIRouter()

task_log: list = []


def send_email(email: str, subject: str, body: str):
    time.sleep(1)
    task_log.append({
        "type": "email",
        "to": email,
        "subject": subject,
        "body": body,
        "status": "sent",
    })
    print(f"[BG] Email sent to {email}: {subject}")


def write_audit_log(action: str, user: str):
    task_log.append({"type": "audit", "action": action, "user": user})
    print(f"[BG] Audit: {user} performed {action}")


class OrderRequest(BaseModel):
    user_email: str
    product: str
    quantity: int


@router.post("/order")
def place_order(order: OrderRequest, background_tasks: BackgroundTasks):
    background_tasks.add_task(
        send_email,
        email=order.user_email,
        subject="Order Confirmation",
        body=f"You ordered {order.quantity}x {order.product}",
    )
    background_tasks.add_task(write_audit_log, action="place_order", user=order.user_email)
    return {"message": "Order placed", "product": order.product}


@router.get("/log")
def get_log():
    return {"task_log": task_log}
