import random
import uuid
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Dict, List, Optional


@dataclass
class Voucher:
    code: str
    discount_pct: int
    source: str
    expiration_date: date
    used: bool = False

    def is_valid(self) -> bool:
        return not self.used and date.today() <= self.expiration_date


@dataclass
class User:
    username: str
    role: str = "customer"
    points: int = 0
    vouchers: List[Voucher] = field(default_factory=list)
    last_login_date: Optional[date] = None
    store_ratings: Dict[str, int] = field(default_factory=dict)
    product_ratings: Dict[str, int] = field(default_factory=dict)

    @property
    def is_admin(self) -> bool:
        return self.role.lower() == "admin"

    def add_points(self, amount: int) -> None:
        if amount > 0:
            self.points += amount

    def add_voucher(self, discount_pct: int, source: str, days_valid: int = 7) -> Voucher:
        voucher = Voucher(
            code=str(uuid.uuid4()).split('-')[0].upper(),
            discount_pct=discount_pct,
            source=source,
            expiration_date=date.today() + timedelta(days=days_valid),
        )
        self.vouchers.append(voucher)
        return voucher

    def available_vouchers(self) -> List[Voucher]:
        return [v for v in self.vouchers if v.is_valid()]

    def redeem_points_for_voucher(self, cost: int, discount_pct: int) -> Optional[Voucher]:
        if self.points >= cost:
            self.points -= cost
            return self.add_voucher(discount_pct, source=f"Redeem {cost} points", days_valid=14)
        return None


class UserManager:
    def __init__(self) -> None:
        self.users: List[User] = []
        self.admin_credentials = {
            "admin1": "123",
            "admin2": "456",
            "admin3": "789"
        }

    def verify_admin(self, username: str, password: str) -> bool:
        return self.admin_credentials.get(username) == password

    def find_user(self, username: str) -> Optional[User]:
        username = username.strip().lower()
        for user in self.users:
            if user.username.lower() == username:
                return user
        return None

    def create_user(self, username: str, role: str = "customer") -> User:
        user = User(username=username, role=role)
        self.users.append(user)
        return user

    def create_admin(self, username: str = "admin") -> User:
        existing = self.find_user(username)
        if existing is not None:
            return existing
        return self.create_user(username, role="admin")

    def login(self, username: str, role: str = "customer") -> User:
        existing = self.find_user(username)
        if existing:
            return existing
        return self.create_user(username, role=role)

    def process_daily_login(self, user: User) -> Optional[str]:
        if user.is_admin:
            user.last_login_date = date.today()
            return "Admin tidak mendapat reward login harian."
        today = date.today()
        if user.last_login_date == today:
            return None
        user.last_login_date = today
        reward_type = random.choice(["voucher", "points"])
        if reward_type == "voucher":
            discount_pct = random.choice([10, 15, 20, 25])
            voucher = user.add_voucher(discount_pct, source="Daily Login")
            return f"Selamat! Anda mendapat voucher {discount_pct}% dari login harian: {voucher.code}"
        reward_points = random.randint(10, 25)
        user.add_points(reward_points)
        return f"Selamat! Anda mendapat {reward_points} poin dari login harian."

    def process_rating_reward(self, user: User, rating: int, rating_type: str) -> str:
        points_reward = 5 + (rating // 2)
        user.add_points(points_reward)
        voucher_pct = 5 if rating < 4 else 10
        voucher = user.add_voucher(voucher_pct, source=f"Rating {rating_type}")
        return (
            f"Terima kasih rating {rating_type}! Anda mendapat {points_reward} poin dan voucher {voucher_pct}%: {voucher.code}"
        )
