class Vehicle:
    def __init__(self, vehicle_id, brand, model, daily_rate):
        self.vehicle_id = vehicle_id
        self.brand = brand
        self.model = model
        self.daily_rate = daily_rate
        self.is_available = True

    def display_details(self):
        print("\n---------- VEHICLE DETAILS ----------")
        print("Vehicle ID:", self.vehicle_id)
        print("Brand:", self.brand)
        print("Model:", self.model)
        print("Daily Rental Rate: Rs.", self.daily_rate)
        print("Available:", self.is_available)


# Creating a vehicle object
vehicle1 = Vehicle("V001", "Toyota", "Fortuner", 5000)

# Display vehicle information
vehicle1.display_details()

vehicle2 = Vehicle("V002", "Honda", "Civic", 6000)
vehicle2.display_details()

vehicle3 = Vehicle("V003", "Ford", "Ecosport", 4000)
vehicle3.display_details()