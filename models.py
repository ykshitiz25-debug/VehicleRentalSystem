
"""
Defines the core classes for the Vehicle Rental Management System.
OOP concepts demonstrated here:
  - Abstraction   : Vehicle and User are abstract base classes (ABC)
  - Inheritance   : Car / Bike / Van inherit from Vehicle;
                    Admin / Staff / Customer inherit from User
  - Encapsulation : private attributes (__daily_rate, __password) with getters/setters
  - Polymorphism  : calculate_cost() and get_type() behave differently in each subclass
"""
import hashlib
import os
import hmac
from abc import ABC, abstractmethod   # ABC = Abstract Base Class (OOP Abstraction)
# ---------------------------------------------------------------------------
# VEHICLE HIERARCHY  (OOP: Abstraction + Inheritance + Encapsulation + Polymorphism)
# ---------------------------------------------------------------------------

class Vehicle(ABC):
    """
    Abstract base class for all vehicles.
    OOP – Abstraction: cannot be instantiated directly; subclasses must implement
                       get_type() and calculate_cost().
    OOP – Encapsulation: __daily_rate is private (name-mangled); access only via
                         get_daily_rate() / set_daily_rate().
    """

    def __init__(self, vehicle_id, brand, model, daily_rate, status="Available", quantity=1):
        self.vehicle_id = vehicle_id          # public attribute
        self.brand = brand
        self.model = model
        self.__daily_rate = float(daily_rate) # OOP – Encapsulation: private attribute (NPR)
        self.status = status
        self.quantity = int(quantity)         # how many units of this model are in stock

    def get_daily_rate(self):
        """Getter for the private __daily_rate (returns rate in NPR)."""
        return self.__daily_rate

    def set_daily_rate(self, new_rate):
        """Setter with validation – demonstrates controlled access (Encapsulation)."""
        if new_rate <= 0:
            raise ValueError("Daily rate must be more than 0.")
        self.__daily_rate = new_rate

    def get_quantity(self):
        return self.quantity

    def set_quantity(self, qty):
        """Update stock count and keep status consistent with quantity."""
        if qty < 0:
            raise ValueError("Quantity cannot be negative.")
        self.quantity = int(qty)
        # Auto-sync status with stock level
        if self.quantity == 0 and self.status == "Available":
            self.status = "Rented"
        elif self.quantity > 0 and self.status == "Rented":
            self.status = "Available"

    # OOP – Abstraction / Polymorphism: subclasses MUST override these methods
    @abstractmethod
    def get_type(self):
        pass

    @abstractmethod
    def calculate_cost(self, days):
        pass

    def to_line(self):
        """Serialise this vehicle object into a CSV-style string for file storage."""
        return (f"{self.vehicle_id},{self.get_type()},{self.brand},"
                f"{self.model},{self.__daily_rate},{self.status},{self.quantity}")


class Car(Vehicle):
    """
    OOP – Inheritance: Car inherits all attributes and methods from Vehicle.
    OOP – Polymorphism: overrides calculate_cost() with car-specific pricing (NPR).
    """

    def get_type(self):
        return "Car"

    def calculate_cost(self, days):
        # NPR 1000 service fee added to the daily rate
        return (self.get_daily_rate() + 1000) * days


class Bike(Vehicle):
    """
    OOP – Inheritance: Bike inherits from Vehicle.
    OOP – Polymorphism: different cost formula (10 % discount for long rentals).
    """

    def get_type(self):
        return "Bike"

    def calculate_cost(self, days):
        cost = self.get_daily_rate() * days
        if days >= 7:
            cost = cost * 0.9   # 10 % discount for 7+ days
        return cost


class Van(Vehicle):
    """
    OOP – Inheritance: Van inherits from Vehicle.
    OOP – Polymorphism: flat NPR 5000 handling fee on top of daily rate.
    """

    def get_type(self):
        return "Van"

    def calculate_cost(self, days):
        return self.get_daily_rate() * days + 5000

# ---------------------------------------------------------------------------
# USER HIERARCHY  (OOP: Abstraction + Inheritance + Encapsulation)
# ---------------------------------------------------------------------------

class User(ABC):
    """
    Abstract base class for all users of the system.
    OOP – Abstraction: forces every subclass to implement get_role().
    OOP – Encapsulation: __password is private.
    """

    def __init__(self, username, password, full_name):
        self.username = username
        self.__password = password
        self.full_name = full_name

    def set_password(self, password):
        salt = os.urandom(16)

        password_hash = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode(),
            salt,
            200000
        )

        self.__password = salt.hex() + ":" + password_hash.hex()

    def check_password(self, password):
        try:
            salt_hex, stored_hash = self.__password.split(":")
            salt = bytes.fromhex(salt_hex)

            new_hash = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode(),
                salt,
                200000
            )

            return hmac.compare_digest(new_hash.hex(), stored_hash)

        except ValueError:
            return self.__password == password

    def to_line(self):
        return f"{self.username},{self.__password},{self.full_name},{self.get_role()}"

    @abstractmethod
    def get_role(self):
        pass

class Admin(User):
    """OOP – Inheritance: Admin is a specialised User with full system privileges."""

    def get_role(self):
        return "admin"

class Staff(User):
    """OOP – Inheritance: Staff is a specialised User with operational privileges."""

    def get_role(self):
        return "staff"

class Customer(User):
    """OOP – Inheritance: Customer is a specialised User who can rent vehicles."""

    def get_role(self):
        return "customer"
