from enum import StrEnum


class BookingStatus(StrEnum):
    SEARCHED = "searched"
    AVAILABILITY_VERIFIED = "availability_verified"
    CUSTOMER_APPROVED = "customer_approved"
    BOOKING_PENDING = "booking_pending"
    CONFIRMED = "confirmed"
    FAILED = "failed"
    EXPIRED = "expired"
    CANCEL_PENDING = "cancel_pending"
    CANCELLED = "cancelled"
    REFUND_PENDING = "refund_pending"
    REFUNDED = "refunded"


ALLOWED_BOOKING_TRANSITIONS: dict[BookingStatus, set[BookingStatus]] = {
    BookingStatus.SEARCHED: {BookingStatus.AVAILABILITY_VERIFIED, BookingStatus.EXPIRED},
    BookingStatus.AVAILABILITY_VERIFIED: {
        BookingStatus.CUSTOMER_APPROVED,
        BookingStatus.EXPIRED,
        BookingStatus.FAILED,
    },
    BookingStatus.CUSTOMER_APPROVED: {
        BookingStatus.BOOKING_PENDING,
        BookingStatus.EXPIRED,
        BookingStatus.CANCELLED,
    },
    BookingStatus.BOOKING_PENDING: {
        BookingStatus.CONFIRMED,
        BookingStatus.FAILED,
        BookingStatus.EXPIRED,
    },
    BookingStatus.CONFIRMED: {BookingStatus.CANCEL_PENDING},
    BookingStatus.CANCEL_PENDING: {BookingStatus.CANCELLED, BookingStatus.CONFIRMED},
    BookingStatus.CANCELLED: {BookingStatus.REFUND_PENDING},
    BookingStatus.REFUND_PENDING: {BookingStatus.REFUNDED},
    BookingStatus.FAILED: set(),
    BookingStatus.EXPIRED: set(),
    BookingStatus.REFUNDED: set(),
}


class InvalidBookingTransitionError(ValueError):
    """Raised when an unauthorized booking lifecycle transition is attempted."""


def assert_valid_transition(current: BookingStatus, target: BookingStatus) -> None:
    allowed = ALLOWED_BOOKING_TRANSITIONS.get(current, set())
    if target not in allowed:
        raise InvalidBookingTransitionError(
            f"Cannot transition booking from '{current}' to '{target}'."
        )
