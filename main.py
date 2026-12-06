import sqlite3
from contextlib import closing
from database import get_connection
from booking import BookingSystem


def display(rows):
    if not rows:
        print("No records found.")
        return

    for row in rows:
        print(" | ".join(str(value) for value in row))


def main():
    with closing(get_connection()) as conn:
        system = BookingSystem(conn)

        while True:
            print("\n================================")
            print("       TICKETTOWN SYSTEM")
            print("================================")
            print("1. View Venues")
            print("2. View Shows")
            print("3. View Available Seats")
            print("4. View Sample Customers")
            print("5. Create Booking")
            print("6. View Booking")
            print("7. Update Booking Seat")
            print("8. Cancel Booking")
            print("9. Delete Booking")
            print("0. Exit")
            print("================================")

            choice = input("Enter your choice: ")

            try:
                if choice == "1":
                    print("ID | Venue | City")
                    display(system.view_venues())

                elif choice == "2":
                    venue_id = int(input("Enter venue ID: "))
                    print("ID | Show | Date | Time | Price")
                    display(system.view_shows(venue_id))

                elif choice == "3":
                    show_id = int(input("Enter show ID: "))
                    print("Seat ID | Number | Type")
                    display(system.available_seats(show_id))

                elif choice == "4":
                    print("Customer ID | Name")
                    display(system.view_customers())

                elif choice == "5":
                    customer_id = int(input("Customer ID: "))
                    show_id = int(input("Show ID: "))
                    seat_id = int(input("Seat ID: "))

                    booking_id, price = system.create_booking(
                        customer_id, show_id, seat_id
                    )

                    print("Booking successful!")
                    print(f"Booking ID: {booking_id}")
                    print(f"Total price: Rs. {price / 100:.2f}")

                elif choice == "6":
                    booking_id = int(input("Booking ID: "))
                    print("ID | Customer | Show | Venue | Seat")
                    print("Date | Amount | Status")
                    display(system.view_booking(booking_id))

                elif choice == "7":
                    booking_id = int(input("Booking ID: "))
                    seat_id = int(input("New seat ID: "))

                    price = system.update_booking(
                        booking_id, seat_id
                    )

                    print("Booking updated successfully!")
                    print(f"New price: Rs. {price / 100:.2f}")

                elif choice == "8":
                    booking_id = int(input("Booking ID: "))
                    system.cancel_booking(booking_id)
                    print("Booking cancelled successfully!")

                elif choice == "9":
                    booking_id = int(input("Booking ID: "))
                    system.delete_booking(booking_id)
                    print("Booking deleted successfully!")

                elif choice == "0":
                    print("Thank you for using TicketTown!")
                    break

                else:
                    print("Invalid choice. Try again.")

            except sqlite3.IntegrityError as error:
                print("Booking rejected:", error)

            except sqlite3.Error as error:
                print("Database error:", error)

            except ValueError as error:
                print("Error:", error)


if __name__ == "__main__":
    main()
