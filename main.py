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