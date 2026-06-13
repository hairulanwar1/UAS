from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Product:
    id: int
    name: str
    price: int
    stock: int
    rating_total: int = 0
    rating_count: int = 0

    def average_rating(self) -> float:
        if self.rating_count == 0:
            return 0.0
        return self.rating_total / self.rating_count

    def add_rating(self, rating: int) -> None:
        self.rating_total += rating
        self.rating_count += 1


class ProductCatalog:
    def __init__(self) -> None:
        self.products: List[Product] = []

    def add_product(self, product: Product) -> None:
        self.products.append(product)

    def get_product(self, product_id: int) -> Optional[Product]:
        for product in self.products:
            if product.id == product_id:
                return product
        return None

    def list_products(self) -> List[Product]:
        return self.products.copy()

    def sample_catalog(self) -> None:
        self.products = [
            Product(id=1, name="Baju Kemeja", price=120_000, stock=20),
            Product(id=2, name="Sepatu Olahraga", price=220_000, stock=15),
            Product(id=3, name="Tas Ransel", price=180_000, stock=12),
            Product(id=4, name="Jam Tangan", price=300_000, stock=8),
            Product(id=5, name="Headset", price=150_000, stock=10),
        ]
