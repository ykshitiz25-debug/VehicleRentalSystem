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