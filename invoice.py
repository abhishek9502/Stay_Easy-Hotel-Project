import os

def generate_invoice(booking, billing_details):
    os.makedirs("invoices", exist_ok=True)

    booking_id = booking[0]
    invoice_name = f"BK{booking_id:04d}.txt"
    invoice_path = os.path.join("invoices", invoice_name)

    with open(invoice_path, "w",encoding="utf-8") as invoice:
        invoice.write("========== STAYEASY HOTEL INVOICE ==========\n\n")

        invoice.write(f"Booking ID       : BK{booking_id:04d}\n")
        invoice.write(f"Guest Name       : {booking[1]}\n")
        invoice.write(f"Mobile Number    : {booking[2]}\n")
        invoice.write(f"Email            : {booking[3]}\n")
        invoice.write(f"Room Type        : {booking[4]}\n")
        invoice.write(f"Room Number      : {booking[5]}\n")
        invoice.write(f"Number of Guests : {booking[6]}\n")
        invoice.write(f"Check-in Date    : {booking[7]}\n")
        invoice.write(f"Check-out Date   : {booking[8]}\n\n")

        invoice.write("-------------- NIGHTLY BREAKDOWN --------------\n")

        for night in billing_details["nightly_breakdown"]:
            invoice.write(
                f"{night['date']} ({night['day']}) : "
                f"₹{night['room_tariff']:.2f}\n"
            )

        invoice.write("\n-------------- BILL SUMMARY --------------\n")
        invoice.write(f"Room Charges          : ₹{billing_details['room_charges']:.2f}\n")
        invoice.write(f"Extra Guest Charges   : ₹{billing_details['total_extra_guest_charges']:.2f}\n")
        invoice.write(f"Breakfast Charges     : ₹{billing_details['total_breakfast_charges']:.2f}\n")
        invoice.write(f"Long Stay Discount    : ₹{billing_details['long_stay_discount']:.2f}\n")
        invoice.write(f"Loyalty Discount      : ₹{billing_details['loyalty_discount']:.2f}\n")
        invoice.write(f"GST                   : ₹{billing_details['gst_amount']:.2f}\n")
        invoice.write("-------------------------------------------\n")
        invoice.write(f"Total Bill            : ₹{billing_details['total_bill']:.2f}\n")
        invoice.write(f"Amount Paid           : ₹{booking[10]:.2f}\n")

    return invoice_path