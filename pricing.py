from datetime import datetime,timedelta
def calculate_bill(room,number_of_guests,check_in_date,check_out_date,completed_stays):
    check_in_date=datetime.strptime(check_in_date,"%Y-%m-%d").date()
    check_out_date=datetime.strptime(check_out_date,"%Y-%m-%d").date()
    number_of_nights=(check_out_date-check_in_date).days
    room_charges=0
    total_extra_guest_charges=0
    gst_amount=0
    total_breakfast_charges=0
    nightly_breakdown=[]
    current_date=check_in_date
    while current_date<check_out_date:
        day_name=current_date.strftime("%A")
        night_charges=room.tariff(day_name)
        nightly_breakdown.append({
        "date":current_date,
        "day":day_name,
        "room_tariff":night_charges
    })
        room_charges+=night_charges
        extra_guest=0
        if room.roomtype=="DELUXE" or room.roomtype=="SUITE":
            if number_of_guests>2:
                extra_guest=(number_of_guests-2)*800
        if room.roomtype=="STANDARD":
            breakfast_charges=(number_of_guests*350)
            total_breakfast_charges+=breakfast_charges
        else:
            breakfast_charges=0
        if night_charges>7500:
            gst_amount+=((night_charges+breakfast_charges+extra_guest)*0.18)
        else:
            gst_amount+=((night_charges+breakfast_charges+extra_guest)*0.12)
        total_extra_guest_charges+=extra_guest
        current_date+=timedelta(days=1)
    long_stay_discount=0
    if number_of_nights>=7:
        long_stay_discount=room_charges*0.10
    loyalty_discount=0
    if completed_stays>=3:
        loyalty_discount=room_charges*0.05
    room_charges-=(long_stay_discount+loyalty_discount)
    taxable_amount=room_charges+total_breakfast_charges+total_extra_guest_charges
    bill_details={
        "number_of_nights":number_of_nights,
        "room_charges":room_charges,
        "total_extra_guest_charges":total_extra_guest_charges,
        "total_breakfast_charges":total_breakfast_charges,
        "long_stay_discount":long_stay_discount,
        "loyalty_discount":loyalty_discount,
        "total_discount":long_stay_discount+loyalty_discount,
        "gst_amount":gst_amount,
        "taxable_amount":taxable_amount,
        "total_bill":taxable_amount+gst_amount,
        "nightly_breakdown":nightly_breakdown
    }
    return bill_details

