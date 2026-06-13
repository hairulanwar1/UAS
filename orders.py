from dataclasses import dataclass
from typing import List, Optional
from users import User, Voucher
from products import Product


@dataclass
class OrderItem:
    product: Product
    quantity: int


@dataclass
class Order:
    id: int
    user: User
    items: List[OrderItem]
    total_price: int
    discount_applied: int
    voucher: Optional[Voucher]
    status: str = "Pending"


class OrderManager:
    def __init__(self) -> None:
        self.orders: List[Order] = []
        self.next_order_id = 1

    def checkout(self, user: User, items: List[OrderItem], voucher: Optional[Voucher]) -> Order:
        raw_total = sum(item.product.price * item.quantity for item in items)
        discount = 0
        if voucher and voucher.is_valid():
            discount = raw_total * voucher.discount_pct // 100
            voucher.used = True
        final_total = raw_total - discount
        points = max(1, final_total // 10_000)
        user.add_points(points)
        order = Order(
            id=self.next_order_id,
            user=user,
            items=items,
            total_price=final_total,
            discount_applied=discount,
            voucher=voucher,
            status="Pending",
        )
        self.orders.append(order)
        self.next_order_id += 1
        return order

    def list_orders(self) -> List[Order]:
        return self.orders.copy()

    def update_order_status(self, order_id: int, status: str) -> bool:
        for order in self.orders:
            if order.id == order_id:
                order.status = status
                return True
        return False
