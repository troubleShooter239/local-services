from enum import Enum


class Roles(str, Enum):
    ADMIN = 'admin'
    USER = 'user'


class Statuses(str, Enum):
    PENDING = 'pending'
    APPROVED = 'approved'
    REJECTED = 'rejected'


class Tags(str, Enum):
    CHEAP = 'cheap'
    FAST = 'fast'
    YUMMY = 'yummy'


class Promotions(str, Enum):
    VIP_PIN = 'vip_pin'
    RAISE = 'raise'
