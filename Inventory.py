
from pymongo import MongoClient

class InventoryManager:
    def __init__(self):
        client = MongoClient("mongodb://localhost:27017/")
        self.db = client["Stock_Manager"]
        self.collection = self.db["Inventory"]

    def admin_login(self):
        username = input("Enter admin username: ")
        password = input("Enter admin password: ")
        return username == "admin" and password == "admin123"

    def add_item(self):
        item_type = input("Enter item type (Candy/Cookie/Ice Cream): ")
        name = input("Enter item name: ")
        if item_type == "Candy":
            quantity = float(input("Enter quantity : "))
            price_per_kg = float(input("Enter price per kg: "))
            self.collection.insert_one({
                "Type": item_type,
                "Name": name,
                "Quantity": quantity,
                "PricePerKg": price_per_kg
            })
        elif item_type == "Cookie":
            quantity = int(input("Enter quantity in pieces: "))
            price_per_dozen = float(input("Enter price per dozen: "))
            self.collection.insert_one({
                "Type": item_type,
                "Name": name,
                "Quantity": quantity,
                "PricePerDozen": price_per_dozen
            })
        elif item_type == "Ice Cream":
            quantity = int(input("Enter quantity (units): "))
            cost = float(input("Enter cost per unit: "))
            self.collection.insert_one({
                "Type": item_type,
                "Name": name,
                "Quantity": quantity,
                "Cost": cost
            })
        else:
            print("Invalid item type")
        print("✅ Item added successfully.")

    def update_stock(self, name):
        item = self.collection.find_one({"Name": name})
        if item:
            new_quantity = float(input("Enter new quantity: "))
            self.collection.update_one({"Name": name}, {"$set": {"Quantity": new_quantity}})
            print("✅ Quantity updated successfully.")
        else:
            print("❌ Item not found.")

    def display_inventory(self):
        print("\n---------- 📦 INVENTORY ----------")
        for item in self.collection.find():
            print(item)
        print("----------------------------------")

    def reduce_stock_after_sale(self, sold_item):
        record = self.collection.find_one({"Name": sold_item.getName()})
        if not record:
            print(f"⚠️ {sold_item.getName()} not found in inventory.")
            return False  # prevent sale

        current_qty = record.get("Quantity", 0)

        if sold_item.getType() == "Candy":
            required_qty = sold_item.Weight
        elif sold_item.getType() == "Cookie":
            required_qty = sold_item.Quantity
        else:  # Ice Cream or Sundae
            required_qty = 1

        if current_qty < required_qty:
            print(f"🚫 Not enough stock for {sold_item.getName()} (Required: {required_qty}, Available: {current_qty})")
            return False

        self.collection.update_one(
            {"Name": sold_item.getName()},
            {"$set": {"Quantity": current_qty - required_qty}}
        )
        return True
