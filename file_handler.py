
"""
Handles loading and saving of data to/from plain-text files.

Data structures used here:
  - LIST       : vehicles list, rentals list
  - DICTIONARY : users dict (username → User object),
                 VEHICLE_CLASSES / USER_CLASSES lookup maps,
                 each rental record is a dict
"""
import os
import hashlib
from models import Car, Bike, Van, Admin, Staff, Customer
from colors import error

DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
VEHICLES_FILE = os.path.join(DATA_FOLDER, "vehicles.txt")
USERS_FILE = os.path.join(DATA_FOLDER, "users.txt")
RENTALS_FILE = os.path.join(DATA_FOLDER, "rentals.txt")

# DICTIONARY – maps type/role name (string key) → class (value)
# Used for dynamic object creation (factory-style lookup)
VEHICLE_CLASSES = {"Car": Car, "Bike": Bike, "Van": Van}
USER_CLASSES = {"admin": Admin, "staff": Staff, "customer": Customer}


def make_sure_folder_exists():
    if not os.path.exists(DATA_FOLDER):
        os.makedirs(DATA_FOLDER)

def load_vehicles():
    print("Reading vehicles from:", VEHICLES_FILE)
    """
    Load all vehicles from file into a LIST of Vehicle objects.
    If the file does not exist, create seed data and save it.
    """
    vehicles = []
    try:
        with open(VEHICLES_FILE, "r") as file:
            for line in file:
                if line.strip() == "":
                    continue
                try:
                    parts = line.strip().split(",")
                    if len(parts) == 6:
                        vid, vtype, brand, model, rate, status = parts
                        quantity = 1
                    elif len(parts) == 7:
                        vid, vtype, brand, model, rate, status, quantity = parts
                    else:
                        raise ValueError("Unexpected number of fields")

                    vehicle_class = VEHICLE_CLASSES[vtype]
                    vehicles.append(
                        vehicle_class(vid, brand, model, rate, status, quantity)
                    )
                except (ValueError, KeyError):
                    error("Skipped a broken line in vehicles.txt: " + line.strip())
    except FileNotFoundError:
        vehicles = [
            Car("V1", "Toyota", "Fortuner", 6500, "Available", 3),
            Car("V2", "Hyundai", "i20", 5500, "Available", 2),
            Bike("V3", "Honda", "C350", 4500, "Available", 5),
            Bike("V4", "Yamaha", "MT-15", 5000, "Available", 4),
            Van("V5", "Toyota", "HiAce", 9500, "Available", 2),
        ]
        save_vehicles(vehicles)
    return vehicles


def save_vehicles(vehicles):
    """Write a LIST of Vehicle objects back to the text file."""
    make_sure_folder_exists()
    try:
        with open(VEHICLES_FILE, "w") as file:
            for v in vehicles:
                file.write(v.to_line() + "\n")
    except PermissionError:
        error("Could not save vehicles.txt (is the file open somewhere else?)")


def load_users():
    """
    Load all users into a DICTIONARY keyed by username.
    Key = username (str), Value = User subclass object.
    """
    users = {}
    try:
        with open(USERS_FILE, "r") as file:
            for line in file:
                if line.strip() == "":
                    continue
                try:
                    username, password, name, role = line.strip().split(",")
                    users[username] = USER_CLASSES[role](username, password, name)
                except (ValueError, KeyError):
                    error("Skipped a broken line in users.txt: " + line.strip())
    except FileNotFoundError:
        users = {
            "admin": Admin("admin", "admin123", "System Admin"),
            "staff": Staff("staff", "staff123", "Sam Staff"),
            "aashraya": Customer("aashraya", "12345", "Aashraya amatya"),
        }
        save_users(users)
    return users


def save_users(users):
    """Write a DICTIONARY of User objects back to the text file."""
    make_sure_folder_exists()
    try:
        with open(USERS_FILE, "w") as file:
            for user in users.values():
                file.write(user.to_line() + "\n")
    except PermissionError:
        error("Could not save users.txt (is the file open somewhere else?)")

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def load_rentals():
    """
    Load all rentals into a LIST of DICTIONARY records.
    Each rental is a dict with keys: id, username, vehicle_id, days, total, status, start_date.
    """
    rentals = []
    try:
        with open(RENTALS_FILE, "r") as file:
            for line in file:
                if line.strip() == "":
                    continue
                try:
                    parts = line.strip().split(",")
                    if len(parts) == 6:
                        rid, username, vid, days, total, status = parts
                        start_date = ""
                    elif len(parts) == 7:
                        rid, username, vid, days, total, status, start_date = parts
                    else:
                        raise ValueError("Unexpected number of fields")

                    rentals.append({
                        "id": rid,
                        "username": username,
                        "vehicle_id": vid,
                        "days": int(days),
                        "total": float(total),
                        "status": status,
                        "start_date": start_date,
                    })
                except ValueError:
                    error("Skipped a broken line in rentals.txt: " + line.strip())
    except FileNotFoundError:
        save_rentals(rentals)
    return rentals


def save_rentals(rentals):
    """Write a LIST of rental DICTIONARY objects back to the text file."""
    make_sure_folder_exists()
    try:
        with open(RENTALS_FILE, "w") as file:
            for r in rentals:
                start = r.get("start_date", "")
                file.write(
                    f"{r['id']},{r['username']},{r['vehicle_id']},"
                    f"{r['days']},{r['total']},{r['status']},{start}\n"
                )
    except PermissionError:
        error("Could not save rentals.txt (is the file open somewhere else?)")
