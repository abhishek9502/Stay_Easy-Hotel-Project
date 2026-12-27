import main
def menu():
    while True:
        print("\n========== STAYEASY HOTEL ==========")
        print("       Reservation and Billing System")
        print("====================================")
        print("1. View Available Rooms")
        print("2. Book a Room")
        print("3. Check-in")
        print("4. Check-out")
        print("5. Cancel Booking")
        print("6. View Booking Details")
        print("7. View Guest Booking History")
        print("8. Occupancy Report")
        print("9. Revenue Report")
        print("10. Export Bookings")
        print("11. Exit")
        print("====================================")
        try:
            choice=int(input("Select Choice :"))
        except ValueError:
            print("Please enter a valid numeric choice")
        if choice==1:
            main.search_room_availability()
        elif choice==2:
            main.create_booking()
        elif choice==3:
            main.check_in()
        elif choice==4:
            main.check_out()
        elif choice==5:
            main.cancel_booking()
        elif choice==6:
            main.view_booking_details()
        elif choice==7:
            main.guest_stay_history()
        elif choice==8:
            main.occupancy_report()
        elif choice==9:
            main.revenue_report()  
        elif choice==10:
            main.export_bookings()
        elif choice==11:
            print("You have exited from the application")
            break
        else:
            print("Enter a valid Choice from the given options")
        
                
            