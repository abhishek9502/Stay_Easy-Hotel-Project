from abc import ABC,abstractmethod
class Room(ABC):
    def __init__(self,roomno,roomtype,floor):
        self.roomno=roomno
        self.roomtype=roomtype
        self.floor=floor
    @abstractmethod
    def tariff(self,day):
        pass
    @abstractmethod
    def extra_guest_charges(self):
        pass
    @abstractmethod
    def breakfast(self):
        pass

class StandardRoom(Room):
    def __init__(self, roomno, roomtype, floor):
        super().__init__(roomno, roomtype, floor)
    def tariff(self,day):
        if day.upper()=="FRIDAY" or day.upper()=="SATURDAY":
            return 3000
        else:
            return 2500
    def extra_guest_charges(self):
        return 0
    def breakfast(self,number_of_guest):
        return number_of_guest*350
    
class DeluxeRoom(Room):
    def __init__(self, roomno, roomtype, floor):
        super().__init__(roomno, roomtype, floor)
    def tariff(self,day):
        if day.upper()=="FRIDAY" or day.upper()=="SATURDAY":
            return 4800
        else:
            return 4000
    def extra_guest_charges(self,number_of_guest):
         if number_of_guest>2:
             return 800
         else:
             return 0
    def breakfast(self):
        return 0
    
class SuiteRoom(Room):
    def __init__(self, roomno, roomtype, floor):
        super().__init__(roomno, roomtype, floor)
    def tariff(self,day):
        if day.upper()=="FRIDAY" or day.upper()=="SATURDAY":
            return 9000
        else:
            return 7500
    def extra_guest_charges(self,number_of_guest):
         if number_of_guest>2:
             extra=number_of_guest-2
             return 800*extra
         else:
             return 0
    def breakfast(self):
        return 0

class Guest:
    def __init__(self, name, mobile, email):
        self.__name = name
        self.__mobile = mobile
        self.__email = email
 
    def __str__(self):
        return (
            f"Name: {self.__name} | "
            f"Mobile: {self.__mobile} | "
            f"Email: {self.__email}"
        )
class bookings:
    def __init__(self, name, mobile, email,number_of_guest,room_type,check_in,check_out,status):
        self.__name=name
        self.__mobile=mobile
        self.__email=email
        self.number_of_guest=number_of_guest
        self.room_type=room_type
        self.check_in=check_in
        self.check_out=check_out
        self.__status=status
    def __str__(self):
        return (
            f"Name: {self.__name} | "
            f"Mobile: {self.__mobile} | "
            f"Email: {self.__email}  |"
            f"Number OF Guest : {self.number_of_guest} |"
            f"Room Type : {self.room_type} |"
            f"Check IN : {self.check_in} |"
            f"Check_Out : {self.check_out} |"
            f"Status : {self.__status}"
        )


