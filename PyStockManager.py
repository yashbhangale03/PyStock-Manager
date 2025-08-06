'''
Project Name : PyStock Manager
Author : Yash Bhangale
Document Created : 24/04/2025
Last Modified : 25/07/2025
Description : Designed and developed a Python-based system with two modules – Inventory Manager for adding/updating stock
and Checkout System for customer purchases. Utilized Python dictionaries for real-time inventory tracking and validation.
Incorporated exception handling to manage invalid inputs, out-of-stock errors, and ensure a smooth user experience.
Focused on modular design and command-line interaction for retail simulation.
'''


# Useful Libraries

from abc import ABC, abstractmethod        # import module to abstract class
from pymongo import MongoClient
from datetime import datetime
from Inventory import InventoryManager

# ----------------------------- Dessert Base Class
class Dessert(ABC):
    def __init__(self, ItemName):
        self.ItemName = ItemName
        self.Type = ""

    @abstractmethod
    def getCost(self):
        pass

    def getName(self):
        return self.ItemName

    @abstractmethod
    def getType(self):
        pass

# ----------------------------- Candy Class
class Candy(Dessert):
    def __init__(self, ItemName, Weight, PricePerKg):
        super().__init__(ItemName)
        self.Type = "Candy"
        self.Weight = Weight
        self.PricePerKg = PricePerKg

    def getCost(self):
        return (self.Weight / 1000) * self.PricePerKg

    def getType(self):
        return self.Type

# ----------------------------- Cookie Class
class Cookie(Dessert):
    def __init__(self, ItemName, Quantity, PricePerDozen):
        super().__init__(ItemName)
        self.Type = "Cookie"
        self.Quantity = Quantity
        self.PricePerDozen = PricePerDozen

    def getCost(self):
        return (self.Quantity / 12) * self.PricePerDozen

    def getType(self):
        return self.Type

# ----------------------------- Ice cream class
class IceCream(Dessert):
    def __init__(self, ItemName, Cost):
        super().__init__(ItemName)
        self.Type = "Ice Cream"
        self.Cost = Cost

    def getCost(self):
        return self.Cost

    def getType(self):
        return self.Type

class sundae(IceCream):
    def __init__(self, ItemName, ToppingsCost):
        super().__init__(ItemName, 0)
        self.ToppingsCost = ToppingsCost

    def getCost(self):
        return self.ToppingsCost

    def getType(self):
        return "Ice Cream"

# ------------------ Checkout System
class CheckOut:
    def __init__(self):
        self.CashRegister = []
        myClient = MongoClient("mongodb://localhost:27017/")
        self.db = myClient["Stock_Manager"]
        print("✅ Connected to MongoDB, database:", self.db.name)
        self.collection = self.db["Trade Record"]

    def AddToCart(self, item):
        self.CashRegister.append(item)

    def ClearCashRegister(self):
        self.CashRegister.clear()

    def DisplayAllItems(self):
        print("\n------------ 🧾 INVOICE --------------")
        for item in self.CashRegister:
            print(f"{item.getName()} ({item.getType()}): ₹{item.getCost():.2f}")
        print("--------------------------------------")
        print("🧮 Total Cost : ₹", sum(item.getCost() for item in self.CashRegister))

    def RecordCart(self):
        inventory = InventoryManager()
        final_items = []
        for item in self.CashRegister:
            success = inventory.reduce_stock_after_sale(item)
            if success:
                self.collection.insert_one({
                    "Type": item.getType(),
                    "Timestamp": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
                    "Name": item.getName(),
                    "Cost": item.getCost()
                })
                final_items.append(item)
        if final_items:
            print("✅ Sale recorded for items in stock.")
        else:
            print("⚠️ No valid items recorded due to stock issues.")

# ------------------ Main Menu
def main():
    checkout = CheckOut()

    while True:
        print("\n========= 🍨 Dessert Shop =========")
        print("1. Add Candy")
        print("2. Add Cookie")
        print("3. Add Ice Cream")
        print("4. Add Sundae")
        print("5. View Cart")
        print("6. Checkout")
        print("7. Clear Cart")
        print("8. Admin Inventory")
        print("9. Exit")
        print("===================================")

        choice = input("Enter choice: ")
        inventory = InventoryManager()

        if choice == '1':
            name = input("Candy name: ")
            try:
                weight = float(input("Weight (grams): "))
                price = float(input("Price per kg: "))
                record = inventory.collection.find_one({"Name": name})
                if record and record["Quantity"] >= weight:
                    checkout.AddToCart(Candy(name, weight, price))
                    print("✅ Candy added to cart.")
                else:
                    print("🚫 Not enough stock.")
            except ValueError:
                print("❌ Invalid input.")
        elif choice == '2':
            name = input("Cookie name: ")
            try:
                qty = int(input("Quantity: "))
                price = float(input("Price per dozen: "))
                record = inventory.collection.find_one({"Name": name})
                if record and record["Quantity"] >= qty:
                    checkout.AddToCart(Cookie(name, qty, price))
                    print("✅ Cookie added to cart.")
                else:
                    print("🚫 Not enough stock.")
            except ValueError:
                print("❌ Invalid input.")
        elif choice == '3':
            name = input("Ice Cream name: ")
            try:
                cost = float(input("Cost per unit: "))
                record = inventory.collection.find_one({"Name": name})
                if record and record["Quantity"] >= 1:
                    checkout.AddToCart(IceCream(name, cost))
                    print("✅ Ice cream added to cart.")
                else:
                    print("🚫 Not in stock.")
            except ValueError:
                print("❌ Invalid input.")
        elif choice == '4':
            name = input("Sundae name: ")
            try:
                toppings = float(input("Toppings cost: "))
                record = inventory.collection.find_one({"Name": name})
                if record and record["Quantity"] >= 1:
                    checkout.AddToCart(sundae(name, toppings))
                    print("✅ Sundae added.")
                else:
                    print("🚫 Not enough stock.")
            except ValueError:
                print("❌ Invalid input.")
        elif choice == '5':
            checkout.DisplayAllItems()
        elif choice == '6':
            checkout.DisplayAllItems()
            checkout.RecordCart()
        elif choice == '7':
            checkout.ClearCashRegister()
            print("🧹 Cart cleared.")
        elif choice == '8':
            if inventory.admin_login():
                while True:
                    print("\n--- Admin Menu ---")
                    print("1. Add Item")
                    print("2. Update Stock")
                    print("3. View Inventory")
                    print("4. Back")
                    admin_choice = input("Choice: ")
                    if admin_choice == '1':
                        inventory.add_item()
                    elif admin_choice == '2':
                        inventory.update_stock(input("Enter item name: "))
                    elif admin_choice == '3':
                        inventory.display_inventory()
                    elif admin_choice == '4':
                        break
            else:
                print("🚫 Unauthorized access.")
        elif choice == '9':
            print("👋 Thank You for Shopping!")
            break
        else:
            print("❌ Invalid option.")

if __name__ == "__main__":
    main()
