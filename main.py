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