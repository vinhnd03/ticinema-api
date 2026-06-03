from enum import StrEnum


class AgeRating(StrEnum):
    P = "P"
    K = "K"
    T13 = "T13"
    T16 = "T16"
    T18 = "T18"


class BookingStatus(StrEnum):
    AVAILABLE = "AVAILABLE"
    HOLDING = "HOLDING"
    PENDING = "PENDING"
    BOOKED = "BOOKED"


class MovieStatus(StrEnum):
    INCOMING = "INCOMING"
    AVAILABLE = "AVAILABLE"
    ENDED = "ENDED"


class OrderStatus(StrEnum):
    PENDING_PAYMENT = "PENDING_PAYMENT"
    PAID = "PAID"
    PAYMENT_FAILED = "PAYMENT_FAILED"
    CANCELLED = "CANCELLED"


class PaymentMethod(StrEnum):
    VNPAY = "VNPAY"
    MOMO = "MOMO"
    BANK = "BANK"


class PaymentStatus(StrEnum):
    SUCCESS = "SUCCESS"
    PENDING = "PENDING"
    FAIL = "FAIL"


class SeatStatus(StrEnum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"


class SeatType(StrEnum):
    STANDARD = "STANDARD"
    VIP = "VIP"


class ShowtimeStatus(StrEnum):
    ACTIVE = "ACTIVE"
    CANCELLED = "CANCELLED"
    FINISHED = "FINISHED"


class TicketStatus(StrEnum):
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    BOOKED = "BOOKED"


class UserStatus(StrEnum):
    ACTIVE = "ACTIVE"
    BLOCKED = "BLOCKED"
    DELETED = "DELETED"
