from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models
from app.auth import get_current_user

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("/checkout")
def checkout(db: Session = Depends(get_db), user=Depends(get_current_user)):
    cart_items = db.query(models.CartItem).filter(models.CartItem.user_id == user.id).all()
    if not cart_items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    total = 0
    order_items = []

    for item in cart_items:
        product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
        if not product:
            continue
        if product.stock < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Not enough stock for {product.name}"
            )
        total += product.price * item.quantity
        order_items.append({
            "product": product,
            "quantity": item.quantity,
            "price": product.price
        })

    # Create order
    order = models.Order(user_id=user.id, total=total, status="confirmed")
    db.add(order)
    db.flush()  # get order.id before commit

    # Create order items and reduce stock
    for oi in order_items:
        db.add(models.OrderItem(
            order_id=order.id,
            product_id=oi["product"].id,
            quantity=oi["quantity"],
            price=oi["price"]
        ))
        oi["product"].stock -= oi["quantity"]

    # Clear cart
    for item in cart_items:
        db.delete(item)

    db.commit()
    return {"message": "Order placed successfully", "order_id": order.id, "total": total}


@router.get("/my-orders")
def get_my_orders(db: Session = Depends(get_db), user=Depends(get_current_user)):
    orders = db.query(models.Order).filter(models.Order.user_id == user.id).all()
    result = []
    for order in orders:
        items = db.query(models.OrderItem).filter(models.OrderItem.order_id == order.id).all()
        order_data = {
            "id": order.id,
            "total": order.total,
            "status": order.status,
            "created_at": order.created_at,
            "items": []
        }
        for item in items:
            product = db.query(models.Product).filter(models.Product.id == item.product_id).first()
            order_data["items"].append({
                "product_name": product.name if product else "Deleted",
                "quantity": item.quantity,
                "price": item.price
            })
        result.append(order_data)
    return result