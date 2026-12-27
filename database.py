import sqlite3
import exceptions
from datetime import datetime,date
connection=sqlite3.connect("stayeasy.db")
connection.execute("Pragma foreign_keys=On")
cursor=connection.cursor()
cursor.execute("""create table if not exists Guests(
                  mobile_number varchar(10) not null,
                  name varchar(50) not null,
                  email_id varchar(100) not null,
                  Primary Key (mobile_number))""")
cursor.execute("""create table if not exists Bookings(
                  Booking_ID integer Primary key autoincrement,
                  name varchar(50) not null,
                  mobile_number varchar(10) not null,
                  email_id varchar(100) not null,
                  room_type varchar(10),
                  room_no integer not null,
                  number_of_guests int not null,
                  check_in text not null,
                  check_out text not null,
                  status varchar(15) default 'CONFIRMED',
                  paid_amount real not null default 0,
                  gst_amount real not null default 0,
                  cancellation_kept real not null default 0, 
                  foreign key(mobile_number) references guests(mobile_number))""")
connection.commit()
def get_booked_rooms(check_in,check_out):
    cursor.execute("""
                   select room_no from bookings
                   where status in ('CONFIRMED','CHECKED_IN')
                   and check_in < ?
                   and check_out >?""",(check_out,check_in))
    return cursor.fetchall()

def create_booking_transaction(name, mobile_number, email,
                               room_type, room_no,
                               number_of_guests, check_in, check_out,paid_amount,gst_amount):

    try:
        cursor.execute("""
            INSERT OR IGNORE INTO Guests
            (mobile_number, name, email_id)
            VALUES (?, ?, ?)
        """, (mobile_number, name, email))

        cursor.execute("""
            INSERT INTO Bookings
            (name, mobile_number, email_id, room_type,
             room_no, number_of_guests, check_in, check_out,paid_amount,gst_amount)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?,?,?)
        """, (name, mobile_number, email, room_type,
              room_no, number_of_guests, check_in, check_out,paid_amount,gst_amount))

        connection.commit()
        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise
def completed_stays(mobile_number):
    cursor.execute("""select count(*) from bookings
                      where mobile_number=?
                      and status='CHECKED_OUT'""",(mobile_number,))
    return cursor.fetchone()[0]
def checked_in_query(booking_id):
    cursor.execute("""select status,check_in from bookings
                      where booking_id=?""",(booking_id,))

    booking=cursor.fetchone()

    if not booking:
        raise exceptions.BookingNotFoundError("Booking ID not found")

    if booking[0]!="CONFIRMED":
        raise exceptions.InvalidStatusChangeError(
            "Check-in is allowed only for confirmed bookings"
        )

    if booking[1]!=date.today().strftime("%Y-%m-%d"):
        raise exceptions.InvalidDateError(
            "Check-in is allowed only on the booking check-in date"
        )

    cursor.execute("""update bookings
                      set status='CHECKED_IN'
                      where booking_id=?""",(booking_id,))

    connection.commit()
    print("Checked in successfully")

def checked_out_query(booking_id):
    cursor.execute("""select status from bookings
                      where booking_id=?""",(booking_id,))

    booking=cursor.fetchone()
    if not booking:
        raise exceptions.BookingNotFoundError("Booking ID not found")
    if booking[0]!="CHECKED_IN":
        raise exceptions.InvalidStatusChangeError(
            "Check-out is allowed only for checked-in bookings"
        )

    cursor.execute("""update bookings
                      set status='CHECKED_OUT'
                      where booking_id=?""",(booking_id,))

    connection.commit()
    print("Checked out successfully")
def get_booking_details(booking_id):
    cursor.execute("""select booking_id,name,mobile_number,email_id,
                      room_type,room_no,number_of_guests,
                      check_in,check_out,status,paid_amount
                      from bookings
                      where booking_id=?""", (booking_id,))

    booking = cursor.fetchone()

    if not booking:
        raise exceptions.BookingNotFoundError("Booking ID not found")

    return booking
def cancel_booking_query(booking_id):
    cursor.execute("""select status,check_in,paid_amount
                      from bookings
                      where booking_id=?""", (booking_id,))

    booking = cursor.fetchone()

    if not booking:
        raise exceptions.BookingNotFoundError("Booking ID not found")

    if booking[0] != "CONFIRMED":
        raise exceptions.InvalidStatusChangeError(
            "Only confirmed bookings can be cancelled"
        )

    check_in_date = datetime.strptime(booking[1],"%Y-%m-%d").date()
    today = date.today()
    days_difference = (check_in_date - today).days
    if days_difference >= 7:
        refund_amount = booking[2]
    elif days_difference >= 2:
        refund_amount = booking[2] * 0.50
    else:
        refund_amount = 0
    cancellation_kept=booking[2]-refund_amount
    cursor.execute("""update bookings
                      set status='CANCELLED',cancellation_kept=?
                      where booking_id=?""", (cancellation_kept,booking_id,))
    connection.commit()
    return refund_amount
def get_guest_stay_history(mobile_number):
    cursor.execute("""select booking_id,name,room_type,room_no,
                      number_of_guests,check_in,check_out,
                      status,paid_amount
                      from bookings
                      where mobile_number=?
                      order by check_in desc""", (mobile_number,))

    bookings = cursor.fetchall()

    return bookings
def get_occupancy_data(start_date, end_date):
    cursor.execute("""select room_no,check_in,check_out
                      from bookings
                      where status!='CANCELLED'
                      and check_in < ?
                      and check_out > ?""", (end_date, start_date))

    bookings = cursor.fetchall()
    return bookings
def get_revenue_by_room_type():
    cursor.execute("""select room_type, sum(paid_amount)
                      from bookings
                      where status != 'CANCELLED'
                      group by room_type""")

    revenue = cursor.fetchall()
    return revenue
def get_revenue_by_room_type():
    cursor.execute("""select room_type,
                      sum(case when status='CHECKED_OUT' then 1 else 0 end),
                      sum(case when status='CHECKED_OUT'
                          then paid_amount-gst_amount else 0 end),
                      sum(case when status='CHECKED_OUT'
                          then gst_amount else 0 end),
                      sum(cancellation_kept)
                      from bookings
                      group by room_type""")
    revenue = cursor.fetchall()
    return revenue
def all_bookings_for_csv():
    cursor.execute("""select * from bookings""")
    return cursor.fetchall()
