class StayEasyException(Exception):
    pass
class RoomUnavailableError(StayEasyException):
    pass
class InvalidDateError(StayEasyException):
    pass
class InvalidStatusChangeError(StayEasyException):
    pass
class BookingNotFoundError(StayEasyException):
    pass
