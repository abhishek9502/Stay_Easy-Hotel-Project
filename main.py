from datetime import datetime,date,timedelta
from models import StandardRoom,DeluxeRoom,SuiteRoom
import exceptions
from pricing import calculate_bill 
from database import get_booked_rooms,create_booking_transaction
from database import completed_stays,checked_in_query,checked_out_query
from database import get_booking_details,cancel_booking_query,all_bookings_for_csv
from database import get_guest_stay_history,get_occupancy_data,get_revenue_by_room_type
from invoice import generate_invoice
import csv
import menu
with open("roomss.csv","r") as room,open("app.log","w") as app:
    next(room)
    rooms=[]
    seen=set()
    for line in room:
        data=line.strip().split(",")
        if len(data)!=3:
            app.write(f"{line}--Invalid number of columns\n")
            continue
        room_no,room_type,room_floor=data
        room_type=room_type.strip().upper()
        try:
            room_no=int(room_no)
            room_floor=int(room_floor)
        except ValueError:
            app.write(f"{line.strip()}Room number or room floor is not in numeric form\n")
            continue
        if room_no<=0:
            app.write(f"{line.strip()}--Room number cannot be less than 1\n")
            continue
        if room_floor<=0:
            app.write(f"{line.strip()}--Room floor cannot be less than 1\n")
            continue
        if room_type=="":
            app.write(f"{line.strip()}--Room type cannot be empty\n")
            continue
        if room_type not in ["STANDARD","DELUXE","SUITE"]:
            app.write(f"{line.strip()}--Room type is not a valid one\n")
            continue 
        if room_no in seen:
            app.write(f"{line.strip()}--Duplicate room numbers\n")
            continue
        seen.add(room_no)
        if room_type.upper()=="STANDARD":
            room_obj=StandardRoom(room_no,room_type,room_floor)
        elif room_type.upper()=="DELUXE":
            room_obj=DeluxeRoom(room_no,room_type,room_floor)
        else:
            room_obj=SuiteRoom(room_no,room_type,room_floor)
        rooms.append(room_obj)
def search_room_availability():
    while True:
        room_type=input("Enter Room_Type :").strip().upper()
        if room_type=="":
            print("Room type can not be empty re-enter")
            continue
        if room_type not in ("DELUXE", "STANDARD","SUITE"):
            print("room type should be Deluxe or Standard or Suite")
            print("Re-Enter")
            continue
        while True:
            try:
                number_of_guests=int(input("Enter number of guests :"))
                if number_of_guests>4 or number_of_guests<1:
                    print("Number of guests should be in between 1 to 4")
                    continue
            except ValueError:
                print("Number of guests should be in numeric format")
                continue
            break
        break
    while True:
        try:
            check_in=input("Enter Check_In date in the format of DD-MM-YYYY :").strip()
            check_in_date=datetime.strptime(check_in,"%d-%m-%Y").date()
            check_out=input("Enter Check_Out date in the format of DD-MM-YYYY :").strip()
            check_out_date=datetime.strptime(check_out,"%d-%m-%Y").date()
            if check_in_date<date.today():
                print('Check_In date cannot be in past')
                continue
            if check_in_date > date.today() + timedelta(days=180):
                print("Check-in date cannot be more than 180 days from today")
                continue
            if check_in_date>=check_out_date:
                print("Check In date cannot be after checkout")
                print("Enter valid check in and check out date")
                continue
            nights=(check_out_date-check_in_date).days
            if nights>30 or nights<1:
                print("Number of nights should be atleast 1 and cannot be greater than 30")
                continue

            break
        except ValueError:
            print("Enter valid dates which should be in the format of DD-MM-YYYY")
    check_in_date=check_in_date.strftime("%Y-%m-%d")
    check_out_date=check_out_date.strftime("%Y-%m-%d")
    booked_rooms=get_booked_rooms(check_in_date,check_out_date)
    booked_room_numbers=set()
    for i in booked_rooms:
        booked_room_numbers.add(i[0])
    available_rooms=[]
    for room in rooms:
        if room.roomno not in booked_room_numbers and room.roomtype.strip()==room_type:
            available_rooms.append(room)
    if room_type=="STANDARD":
        max_guests=2
    elif room_type=="DELUXE":
        max_guests=3
    else:
        max_guests=4
    if not available_rooms or number_of_guests>max_guests:
        if not available_rooms:
            print("\nRequested room type is not available on selected dates")
        else:
            print("\nRequested room is not suitable as per max_guests")
        alternative_rooms=[]
        for room in rooms:
            if room.roomno in booked_room_numbers:
                continue
            if room.roomtype=="STANDARD" and number_of_guests<=2:
                alternative_rooms.append(room)
            elif room.roomtype=="DELUXE" and number_of_guests<=3:
                alternative_rooms.append(room)
            elif room.roomtype=="SUITE" and number_of_guests<=4:
                alternative_rooms.append(room)
        if alternative_rooms:
            print("\nAlternative room types available as per number of guests")
            display_type=set()
            for room in alternative_rooms:
                if room.roomtype not in display_type:
                    print(room.roomtype)
                    display_type.add(room.roomtype)
        else:
            print("\nNO Alternative room types available for the given dates")
        return [],room_type,number_of_guests,check_in_date,check_out_date
    else:
        print("\nAvailable Rooms :")
        for room in available_rooms:
            print(f"Room Number:{room.roomno}")
            print(f"Room Type :{room.roomtype}")
            print(f"Floor :{room.floor}")
            print("------------------------------")
        print(f"Total Available Rooms {len(available_rooms)}")
    return available_rooms,room_type,number_of_guests,check_in_date,check_out_date

def create_booking():
    available_rooms,room_type,number_of_guests,check_in_date,check_out_date=search_room_availability()
    if not available_rooms:
        return
    while True:
        name=input("Enter Your name here :").strip().upper()
        if name=="":
            print("Name cannot be empty re-enter your details")
            continue
        break
    while True:
        email=input("Enter your email id :").strip().lower()
        if email=="" or "@" not in email:
            print("Invalid Email Id re-enter")
            continue
        break
    while True:
        mobile_number=input("Enter your mobile number without country code it should be of length 10 digits :").strip()
        if len(mobile_number)!=10 or not mobile_number.isdigit():
            print("Mobile number should be of length 10")
            continue
        if mobile_number[0] not in "6789":
            print("Invalid mobile number re-enter")
            continue
        break
    alloted_room=min(available_rooms,key=lambda room:room.roomno)
    print(f"Alloted Room Number:{alloted_room.roomno}")
    get_completed_stays=completed_stays(mobile_number)
    billing_details=calculate_bill(alloted_room,number_of_guests,check_in_date,check_out_date,get_completed_stays)
    print("\n---------- BILL DETAILS ----------")
    print(f"Number of Nights       : {billing_details['number_of_nights']}")
    print(f"Room Charges           : ₹{billing_details['room_charges']:.2f}")
    print(f"Extra Guest Charges    : ₹{billing_details['total_extra_guest_charges']:.2f}")
    print(f"Breakfast Charges      : ₹{billing_details['total_breakfast_charges']:.2f}")
    print(f"Long Stay Discount     : ₹{billing_details['long_stay_discount']:.2f}")
    print(f"Loyalty Discount       : ₹{billing_details['loyalty_discount']:.2f}")
    print(f"GST                    : ₹{billing_details['gst_amount']:.2f}")
    print("----------------------------------")
    print(f"Total Payable          : ₹{billing_details['total_bill']:.2f}")
    total_payable=billing_details['total_bill']
    choice=input("Enter yes if paid :").strip().upper()
    if choice=="YES":
        try:
            booking_id=create_booking_transaction(name, mobile_number, email,
                               room_type, alloted_room.roomno,
                               number_of_guests, check_in_date, check_out_date,total_payable,billing_details['gst_amount'])
            print(f"Booking created successfully Booking Id is :{booking_id}")
        except Exception as e:
            print(f"Booking failed {e}")
    else:
        print("Amount not paid booking is failed")

def check_in():
    while True:
        try:
            booking_id=int(input("Enter Booking ID: "))
            if booking_id<=0:
                print("Booking ID should be greater than 0")
                continue
            break
        except ValueError:
            print("Enter a valid Booking ID")
    try:
        checked_in_query(booking_id)
    except exceptions.StayEasyException as e:
        print(e)
def check_out():
    while True:
        try:
            booking_id = int(input("Enter Booking ID: "))
            if booking_id <= 0:
                print("Booking ID should be greater than 0")
                continue
            break
        except ValueError:
            print("Enter a valid Booking ID")

    try:
        booking = get_booking_details(booking_id)

        if booking[9] != "CHECKED_IN":
            raise exceptions.InvalidStatusChangeError(
                "Check-out is allowed only for checked-in bookings"
            )

        room = None
        for available_room in rooms:
            if available_room.roomno == booking[5]:
                room = available_room
                break

        billing_details = calculate_bill(
            room,
            booking[6],
            booking[7],
            booking[8],
            completed_stays(booking[2])
        )

        invoice_path = generate_invoice(booking, billing_details)

        checked_out_query(booking_id)

        print("Check-out completed successfully")
        print(f"Invoice generated: {invoice_path}")
    except exceptions.StayEasyException as e:
        print(e)

def cancel_booking():
    while True:
        try:
            booking_id = int(input("Enter Booking ID: "))
            if booking_id <= 0:
                print("Booking ID should be greater than 0")
                continue
            break

        except ValueError:
            print("Enter a valid Booking ID")

    try:
        refund_amount = cancel_booking_query(booking_id)

        print("Booking cancelled successfully")
        print(f"Refund Amount : ₹{refund_amount:.2f}")
    except exceptions.StayEasyException as e:
        print(e)

def view_booking_details():
    while True:
        try:
            booking_id = int(input("Enter Booking ID: "))

            if booking_id <= 0:
                print("Booking ID should be greater than 0")
                continue

            break

        except ValueError:
            print("Enter a valid Booking ID")

    try:
        booking = get_booking_details(booking_id)

        print("\n========== BOOKING DETAILS ==========")
        print(f"Booking ID       : BK{booking[0]:04d}")
        print(f"Guest Name       : {booking[1]}")
        print(f"Mobile Number    : {booking[2]}")
        print(f"Email            : {booking[3]}")
        print(f"Room Type        : {booking[4]}")
        print(f"Room Number      : {booking[5]}")
        print(f"Number of Guests : {booking[6]}")
        print(f"Check-in Date    : {booking[7]}")
        print(f"Check-out Date   : {booking[8]}")
        print(f"Booking Status   : {booking[9]}")
        print(f"Paid Amount      : ₹{booking[10]:.2f}")
        print("=====================================")

    except exceptions.StayEasyException as e:
        print(e)

def guest_stay_history():
    while True:
        mobile_number = input("Enter Mobile Number: ").strip()

        if not mobile_number.isdigit() or len(mobile_number) != 10:
            print("Enter a valid 10-digit mobile number")
            continue

        if mobile_number[0] not in "6789":
            print("Invalid mobile number")
            continue

        break

    bookings = get_guest_stay_history(mobile_number)

    if not bookings:
        print("No booking history found for this mobile number")
        return

    print("\n========== GUEST STAY HISTORY ==========")

    for booking in bookings:
        print(f"\nBooking ID       : BK{booking[0]:04d}")
        print(f"Guest Name       : {booking[1]}")
        print(f"Room Type        : {booking[2]}")
        print(f"Room Number      : {booking[3]}")
        print(f"Number of Guests : {booking[4]}")
        print(f"Check-in Date    : {booking[5]}")
        print(f"Check-out Date   : {booking[6]}")
        print(f"Booking Status   : {booking[7]}")
        print(f"Paid Amount      : ₹{booking[8]:.2f}")
        print("----------------------------------------")

def occupancy_report():
    while True:
        try:
            start_date = input("Enter Start Date (DD-MM-YYYY): ")
            end_date = input("Enter End Date (DD-MM-YYYY): ")
            start_date = datetime.strptime(start_date, "%d-%m-%Y").date()
            end_date = datetime.strptime(end_date, "%d-%m-%Y").date()

            if end_date <= start_date:
                print("End date must be after start date")
                continue
            break
        except ValueError:
            print("Enter valid dates")
    start_date = start_date.strftime("%Y-%m-%d")
    end_date = end_date.strftime("%Y-%m-%d")
    bookings = get_occupancy_data(start_date, end_date)
    total_rooms = len(rooms)

    if total_rooms == 0:
        print("No rooms available in the hotel")
        return

    start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
    end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

    current_date = start_date
    total_occupancy_percentage = 0
    number_of_nights = (end_date - start_date).days

    print("\n========== OCCUPANCY REPORT ==========")
    print(f"Total Rooms: {total_rooms}")

    while current_date < end_date:
        occupied_rooms = set()

        for booking in bookings:
            room_no = booking[0]
            check_in = datetime.strptime(booking[1], "%Y-%m-%d").date()
            check_out = datetime.strptime(booking[2], "%Y-%m-%d").date()

            if check_in <= current_date < check_out:
                occupied_rooms.add(room_no)

        occupied = len(occupied_rooms)
        occupancy_percentage = (occupied / total_rooms) * 100

        total_occupancy_percentage += occupancy_percentage

        print(f"\nDate                 : {current_date}")
        print(f"Occupied Rooms       : {occupied}")
        print(f"Total Rooms          : {total_rooms}")
        print(f"Occupancy Percentage : {occupancy_percentage:.2f}%")

        current_date += timedelta(days=1)

    average_occupancy = total_occupancy_percentage / number_of_nights

    print("\n--------------------------------------")
    print(f"Average Occupancy    : {average_occupancy:.2f}%")
    print("======================================")

def revenue_report():
    revenue = get_revenue_by_room_type()

    print("\n================ REVENUE REPORT ================")
    print(f"{'Room Type':<12}{'Stays':<8}{'Room Revenue':<16}{'GST':<12}{'Cancellation Kept':<18}")

    room_types = ["STANDARD", "DELUXE", "SUITE"]

    for room_type in room_types:
        completed_stays = 0
        room_revenue = 0
        gst_amount = 0
        cancellation_amount = 0

        for record in revenue:
            if record[0] == room_type:
                completed_stays = record[1] or 0
                room_revenue = record[2] or 0
                gst_amount = record[3] or 0
                cancellation_amount = record[4] or 0
                break

        print(f"{room_type:<12}{completed_stays:<8}{room_revenue:<16.2f}{gst_amount:<12.2f}{cancellation_amount:<18.2f}")

    print("================================================")
def export_bookings():
    bookings = all_bookings_for_csv()

    with open("bookings_export.csv", "w", newline="") as file:
        writer = csv.writer(file)

        writer.writerow([
            "Booking_ID", "Name", "Mobile_Number", "Email_ID",
            "Room_Type", "Room_No", "Number_Of_Guests",
            "Check_In", "Check_Out", "Status", "Paid_Amount",
            "GST_Amount", "Cancellation_Kept"
        ])

        writer.writerows(bookings)

    print("Bookings exported successfully to bookings_export.csv")

if __name__=="__main__":
    menu.menu()






