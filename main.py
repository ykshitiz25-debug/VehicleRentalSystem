"""
Main application logic for the Vehicle Rental Management System.
Data structures used throughout:
  - TUPLE  : VEHICLE_TYPES, STATUSES  (immutable fixed collections)
  - LIST   : vehicles, rentals, list-comprehensions for filtering
  - DICTIONARY : users, dashboard option maps, individual rental records
  - SET    : used in the business report for unique customers / brands
OOP concepts used:
  - Objects created from classes defined in models.py
  - Polymorphism when calling get_type() / calculate_cost() on any Vehicle
  - Encapsulation when accessing rates via getters/setters
"""
import getpass
from datetime import date, timedelta
from colors import (title, success, error, info, menu_option, status_color,
                    CYAN, YELLOW, GREEN, BOLD, RESET)
from file_handler import (load_vehicles, save_vehicles, load_users, save_users,
                          load_rentals, save_rentals, VEHICLE_CLASSES)
from models import Customer

# TUPLE – immutable ordered collections of fixed options
VEHICLE_TYPES = ("Car", "Bike", "Van")                          # TUPLE
STATUSES = ("Available", "Rented", "Maintenance")               # TUPLE

# LIST – ordered, mutable collections loaded from files
vehicles = load_vehicles()   # LIST of Vehicle objects (Car / Bike / Van)
users = load_users()         # DICTIONARY: username → User object
rentals = load_rentals()     # LIST of DICTIONARY rental records

# ---------------------------------------------------------------------------
# INPUT HELPERS
# ---------------------------------------------------------------------------

def get_number(prompt, minimum=1):
    """Keep asking until the user types a valid number."""
    while True:
        try:
            number = float(input(prompt))
            if number < minimum:
                error(f"Please enter a number of at least {minimum}.")
            else:
                return number
        except ValueError:
            error("That is not a number. Try again.")


def get_text(prompt):
    """Keep asking until the user types something (no commas allowed)."""
    while True:
        text = input(prompt).strip()
        if text == "":
            error("This cannot be empty.")
        elif "," in text:
            error("Please do not use commas.")
        else:
            return text

# ---------------------------------------------------------------------------
# UTILITY HELPERS
# ---------------------------------------------------------------------------

def find_vehicle(vehicle_id):
    """Search the vehicles LIST for a matching ID; return the object or None."""
    for v in vehicles:   # iterate over LIST
        if v.vehicle_id.upper() == vehicle_id.upper():
            return v
    return None

def next_id(prefix, existing_ids):
    """
    Make a new ID like V6 or R3.
    existing_ids is a LIST of current ID strings.
    Uses a LIST comprehension to extract numeric parts.
    """
    # LIST comprehension – builds a temporary LIST of integers
    numbers = [int(i[1:]) for i in existing_ids if i[1:].isdigit()]
    return prefix + str(max(numbers, default=0) + 1)


def pause():
    input(f"\n{CYAN}Press Enter to continue...{RESET}")


def format_npr(amount):
    """Format a number as Nepali Rupees (NPR)."""
    return f"NPR {amount:,.2f}"


def remaining_days(rental):
    """
    Calculate how many days remain until a rented vehicle becomes available.
    rental is a DICTIONARY with keys: status, days, start_date.
    """
    if rental["status"] != "Active":
        return 0
    start_str = rental.get("start_date", "")
    if not start_str:
        return rental["days"]   # fallback: full period remaining
    try:
        start = date.fromisoformat(start_str)
    except ValueError:
        return rental["days"]
    end = start + timedelta(days=rental["days"])
    left = (end - date.today()).days
    return max(0, left)

# ---------------------------------------------------------------------------
# VEHICLE DISPLAY  (READ)
# ---------------------------------------------------------------------------

def show_vehicles(vehicle_list):
    """
    Print vehicles in a coloured table.
    vehicle_list is a LIST of Vehicle objects.
    OOP – Polymorphism: v.get_type() and v.get_daily_rate() work on any subclass.
    """
    if len(vehicle_list) == 0:
        info("No vehicles found.")
        return
    print(f"\n{BOLD}{CYAN}  {'ID':<5}{'Type':<7}{'Brand':<12}{'Model':<12}"
          f"{'Rate/day (NPR)':<16}{'Qty':<5}Status{RESET}")
    print(CYAN + "  " + "-" * 68 + RESET)
    for v in vehicle_list:   # iterate over LIST of objects
        print(f"  {YELLOW}{v.vehicle_id:<5}{RESET}{v.get_type():<7}{v.brand:<12}"
              f"{v.model:<12}{v.get_daily_rate():<16.2f}{v.quantity:<5}"
              f"{status_color(v.status)}")


def show_available_vehicles():
    """
    Filter the vehicles LIST to only those that are Available with stock > 0.
    Uses a LIST comprehension.
    """
    # LIST comprehension – creates a new filtered LIST
    available = [v for v in vehicles if v.status == "Available" and v.quantity > 0]
    show_vehicles(available)


def search_vehicles():
    """Search the vehicles LIST by brand, model or type."""
    word = input("Type a brand, model or type to search: ").strip().lower()
    results = []   # empty LIST to collect matches
    for v in vehicles:
        if (word in v.brand.lower() or word in v.model.lower()
                or word in v.get_type().lower()):
            results.append(v)   # append matching object to LIST
    show_vehicles(results)

# ---------------------------------------------------------------------------
# VEHICLE CRUD
# ---------------------------------------------------------------------------

def add_vehicle():
    """CREATE – add a new vehicle object to the vehicles LIST."""
    print("Vehicle types:")
    # enumerate over the VEHICLE_TYPES TUPLE
    for number, vtype in enumerate(VEHICLE_TYPES, start=1):
        menu_option(number, vtype)
    choice = int(get_number("Choose type (1-3): "))
    if choice > 3:
        error("Invalid type.")
        return
    vtype = VEHICLE_TYPES[choice - 1]   # index into TUPLE
    brand = get_text("Brand: ")
    model = get_text("Model: ")
    rate = get_number("Daily rate (NPR): ")
    quantity = int(get_number("Quantity in stock: ", minimum=1))

    # LIST comprehension to gather existing IDs
    new_id = next_id("V", [v.vehicle_id for v in vehicles])
    # DICTIONARY lookup → correct Vehicle subclass (OOP Polymorphism)
    vehicle_class = VEHICLE_CLASSES[vtype]
    # OOP – create a new object and append it to the LIST
    vehicles.append(vehicle_class(new_id, brand, model, rate, "Available", quantity))
    save_vehicles(vehicles)
    success(f"{vtype} {brand} {model} added with ID {new_id} "
            f"(Qty: {quantity}, Rate: {format_npr(rate)}/day)")


def update_vehicle():
    """UPDATE – change daily rate, status, or quantity of a vehicle object."""
    show_vehicles(vehicles)
    v = find_vehicle(input("\nEnter vehicle ID to update: "))
    if v is None:
        error("Vehicle not found.")
        return
    menu_option(1, "Change daily rate (NPR)")
    menu_option(2, "Change status (Available / Maintenance)")
    menu_option(3, "Change quantity")
    choice = input("Choose: ")
    try:
        if choice == "1":
            # OOP – Encapsulation: rate changed only through the setter
            v.set_daily_rate(get_number("New daily rate (NPR): "))
        elif choice == "2":
            if v.status == "Rented" and v.quantity == 0:
                error("All units are currently rented. Return some first.")
                return
            if v.status == "Maintenance":
                v.status = "Available" if v.quantity > 0 else "Rented"
            else:
                if v.quantity <= 0:
                    error("Cannot set Maintenance while quantity is 0.")
                    return
                v.status = "Maintenance" if v.status == "Available" else "Available"
        elif choice == "3":
            new_qty = int(get_number("New quantity: ", minimum=0))
            v.set_quantity(new_qty)   # OOP – method on the object
        else:
            error("Invalid choice.")
            return
        save_vehicles(vehicles)
        success(f"{v.vehicle_id} updated. Status: {v.status}, "
                f"Rate: {format_npr(v.get_daily_rate())}/day, Qty: {v.quantity}")
    except ValueError as problem:
        error(str(problem))


def delete_vehicle():
    """DELETE – remove a vehicle object from the vehicles LIST."""
    show_vehicles(vehicles)
    v = find_vehicle(input("\nEnter vehicle ID to delete: "))
    if v is None:
        error("Vehicle not found.")
    elif v.status == "Rented" or v.quantity == 0:
        error("You cannot delete a vehicle that has active rentals / zero stock.")
    else:
        vehicles.remove(v)   # remove object from LIST
        save_vehicles(vehicles)
        success(f"Vehicle {v.vehicle_id} deleted.")

# ---------------------------------------------------------------------------
# RENTAL OPERATIONS
# ---------------------------------------------------------------------------

def rent_vehicle(username):
    """
    Customer rents a vehicle.
    Creates a new rental DICTIONARY and appends it to the rentals LIST.
    Decrements the vehicle's quantity.
    """
    show_available_vehicles()
    v = find_vehicle(input("\nEnter vehicle ID to rent: "))
    if v is None:
        error("Vehicle not found.")
        return
    if v.status != "Available" or v.quantity <= 0:
        error("Sorry, this vehicle is not available.")
        return
    days = int(get_number("How many days? "))
    # OOP – Polymorphism: calculate_cost() differs per vehicle type
    total = v.calculate_cost(days)
    info(f"Total cost for {days} day(s): {format_npr(total)}")

    if input("Confirm booking? (y/n): ").lower() == "y":
        # DICTIONARY – one rental record
        rental = {
            "id": next_id("R", [r["id"] for r in rentals]),  # LIST comprehension
            "username": username,
            "vehicle_id": v.vehicle_id,
            "days": days,
            "total": total,
            "status": "Active",
            "start_date": date.today().isoformat(),
        }
        rentals.append(rental)          # append DICT to LIST
        v.set_quantity(v.quantity - 1)  # OOP – method call on vehicle object
        save_rentals(rentals)
        save_vehicles(vehicles)
        success(f"Booked! Your rental ID is {rental['id']}. "
                f"Vehicle becomes available again in {days} day(s).")
    else:
        info("Booking cancelled.")


def show_rentals(username=None):
    """
    Show rentals from the rentals LIST.
    If username is given, filter to that customer's rentals (LIST comprehension)
    and display remaining days until the vehicle is available.
    """
    # LIST comprehension – filter rentals by username (or keep all)
    my_list = [r for r in rentals if username is None or r["username"] == username]
    if len(my_list) == 0:
        info("No rentals found.")
        return

    if username is not None:
        # Customer view – extra column for days-until-available
        print(f"\n{BOLD}{CYAN}  {'ID':<6}{'Vehicle':<9}{'Days':<6}"
              f"{'Total (NPR)':<14}{'Status':<12}Days until available{RESET}")
        print(CYAN + "  " + "-" * 62 + RESET)
        for r in my_list:   # each r is a DICTIONARY
            color = GREEN if r["status"] == "Returned" else YELLOW
            left = remaining_days(r)
            left_text = str(left) if r["status"] == "Active" else "-"
            print(f"  {r['id']:<6}{r['vehicle_id']:<9}{r['days']:<6}"
                  f"{r['total']:<14.2f}{color}{r['status']:<12}{RESET}{left_text}")
    else:
        # Staff / Admin view
        print(f"\n{BOLD}{CYAN}  {'ID':<6}{'Customer':<12}{'Vehicle':<9}{'Days':<6}"
              f"{'Total (NPR)':<14}Status{RESET}")
        print(CYAN + "  " + "-" * 58 + RESET)
        for r in my_list:
            color = GREEN if r["status"] == "Returned" else YELLOW
            print(f"  {r['id']:<6}{r['username']:<12}{r['vehicle_id']:<9}"
                  f"{r['days']:<6}{r['total']:<14.2f}{color}{r['status']}{RESET}")


def return_vehicle():
    """Process a return: update rental DICT status and restore vehicle quantity."""
    show_rentals()
    rental_id = input("\nEnter rental ID being returned: ").strip().upper()
    for r in rentals:   # iterate LIST of DICT
        if r["id"] == rental_id and r["status"] == "Active":
            r["status"] = "Returned"   # update value inside the DICTIONARY
            v = find_vehicle(r["vehicle_id"])
            if v:
                v.set_quantity(v.quantity + 1)  # OOP – method on object
            save_rentals(rentals)
            save_vehicles(vehicles)
            success(f"Rental {rental_id} returned. Amount paid: {format_npr(r['total'])}")
            return
    error("No active rental with that ID.")

# ---------------------------------------------------------------------------
# USER MANAGEMENT
# ---------------------------------------------------------------------------

def show_users():
    """Display all users stored in the users DICTIONARY."""
    print(f"\n{BOLD}{CYAN}  {'Username':<12}{'Full name':<20}Role{RESET}")
    print(CYAN + "  " + "-" * 40 + RESET)
    for user in users.values():   # iterate DICTIONARY values (User objects)
        # OOP – Polymorphism: get_role() returns different strings per subclass
        print(f"  {YELLOW}{user.username:<12}{RESET}{user.full_name:<20}"
              f"{user.get_role()}")


def register():
    """Anyone can create a Customer account."""
    title("REGISTER NEW CUSTOMER")

    username = get_text("Choose a username: ").lower()

    if username in users:
        error("That username is already taken.")
        return

    password = get_text("Choose a password: ")
    full_name = get_text("Your full name: ")

    customer = Customer(username, password, full_name)
    customer.set_password(password)

    users[username] = customer
    save_users(users)

    success("Account created! You can log in now.")


def delete_user(current_user):
    """Remove a user entry from the users DICTIONARY."""
    show_users()
    username = input("\nEnter username to delete: ").strip().lower()
    if username == current_user.username:
        error("You cannot delete yourself.")
    elif username not in users:
        error("User not found.")
    else:
        del users[username]   # delete key from DICTIONARY
        save_users(users)
        success(f"User '{username}' deleted.")

# ---------------------------------------------------------------------------
# BUSINESS REPORT
# ---------------------------------------------------------------------------

def show_report():
    """
    Aggregate statistics.
    Demonstrates SET (unique values) and LIST comprehensions.
    """
    title("BUSINESS REPORT")
    total_money = sum(r["total"] for r in rentals)

    # SET – automatically removes duplicates
    customers_who_rented = {r["username"] for r in rentals}
    brands = {v.brand for v in vehicles}

    total_units = sum(v.quantity for v in vehicles)
    info(f"Total vehicle models : {len(vehicles)}")
    info(f"Total units in stock : {total_units}")

    for status in STATUSES:
        count = len([v for v in vehicles if v.status == status])
        print(f"      {status_color(status)}{' ' * (12 - len(status))}: {count} model(s)")

    info(f"Total rentals        : {len(rentals)}")
    info(f"Total income         : {format_npr(total_money)}")
    info(f"Different customers  : {len(customers_who_rented)}")
    info(f"Brands in fleet      : {', '.join(sorted(brands))}")

# ---------------------------------------------------------------------------
# DASHBOARDS
# ---------------------------------------------------------------------------

def run_dashboard(user, heading, options):
    """
    Generic menu loop.
    options is a DICTIONARY: key = menu number (str),
    value = (label str, callable function)
    """
    while True:
        title(f"{heading}  -  Welcome {user.full_name}")
        for number, (text, _) in options.items():
            menu_option(number, text)

        menu_option(0, "Logout")
        choice = input(f"\n{GREEN}Choose an option: {RESET}").strip()

        if choice == "0":
            success("Logged out.")
            break
        elif choice in options:
            text, function = options[choice]
            title(text.upper())
            try:
                function()
            except Exception as problem:
                error(f"Something went wrong: {problem}")
            pause()
        else:
            error("Invalid option. Try again.")


def admin_dashboard(user):
    # DICTIONARY of menu options
    options = {
        "1": ("View all vehicles", lambda: show_vehicles(vehicles)),
        "2": ("Add vehicle", add_vehicle),
        "3": ("Update vehicle", update_vehicle),
        "4": ("Delete vehicle", delete_vehicle),
        "5": ("View users", show_users),
        "6": ("Delete user", lambda: delete_user(user)),
        "7": ("View all rentals", show_rentals),
        "8": ("Business report", show_report),
    }
    run_dashboard(user, "ADMIN DASHBOARD", options)


def staff_dashboard(user):
    # DICTIONARY of menu options
    options = {
        "1": ("View all vehicles", lambda: show_vehicles(vehicles)),
        "2": ("Search vehicles", search_vehicles),
        "3": ("Update vehicle (rate / maintenance / qty)", update_vehicle),
        "4": ("View all rentals", show_rentals),
        "5": ("Process a return", return_vehicle),
    }
    run_dashboard(user, "STAFF DASHBOARD", options)


def customer_dashboard(user):
    # DICTIONARY of menu options
    options = {
        "1": ("View available vehicles", show_available_vehicles),
        "2": ("Search vehicles", search_vehicles),
        "3": ("Rent a vehicle", lambda: rent_vehicle(user.username)),
        "4": ("My rentals", lambda: show_rentals(user.username)),
    }
    run_dashboard(user, "CUSTOMER DASHBOARD", options)


# DICTIONARY – maps role name → dashboard function
DASHBOARDS = {
    "admin": admin_dashboard,
    "staff": staff_dashboard,
    "customer": customer_dashboard,
}

# ---------------------------------------------------------------------------
# LOGIN / MAIN MENU
# ---------------------------------------------------------------------------

def login():
    title("LOGIN")

    username = input("Username: ").strip().lower()
    password = getpass.getpass("Password: ")

    user = users.get(username)

    if user is not None and user.check_password(password):
        # Upgrade old plain-text passwords after successful login
        user.set_password(password)
        save_users(users)

        success(f"Login successful! You are logged in as {user.get_role()}.")
        DASHBOARDS[user.get_role()](user)

    else:
        error("Wrong username or password.")


def main():
    while True:
        title("VEHICLE RENTAL MANAGEMENT SYSTEM")
        menu_option(1, "Login")
        menu_option(2, "Register as a customer")
        menu_option(3, "Exit")

        choice = input(f"\n{GREEN}Choose an option: {RESET}").strip()

        if choice == "1":
            login()
        elif choice == "2":
            register()
        elif choice == "3":
            success("Thank you for using the system. Goodbye!")
            break
        else:
            error("Invalid option. Please choose 1, 2 or 3.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nProgram closed.")
