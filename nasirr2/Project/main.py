# main.py
import os
import json
from datetime import date
from products import Product, PerishableProduct, ElectronicProduct
from suppliers import Supplier
from inventory import Inventory
from alerts import AlertManager
from AI import AI
from ai_assistant import ReorderAssistant
from sorting import merge_sort
from exceptions import OutOfStockError, UnknownProductError, ValidationError
import subprocess

DATA_DIR = "data"

def init_sample_data():
    os.makedirs(DATA_DIR, exist_ok=True)
    
    # Sample Suppliers
    suppliers_file = os.path.join(DATA_DIR, "suppliers.json")
    if not os.path.exists(suppliers_file):
        sups = [
            {"supplier_code": "SUP-01", "name": "Global Tech Corp", "lead_time": 4},
            {"supplier_code": "SUP-02", "name": "FreshFarms Produce", "lead_time": 2},
            {"supplier_code": "SUP-03", "name": "OfficeParts Direct", "lead_time": 5}
        ]
        with open(suppliers_file, "w", encoding="utf-8") as f:
            json.dump(sups, f, indent=2)

    # Sample Products
    products_file = os.path.join(DATA_DIR, "products.json")
    if not os.path.exists(products_file):
        prods = [
            {"type": "electronic", "sku": "SKU-101", "name": "Wireless Mouse", "price": 25.0, "supplier_code": "SUP-01", "warranty_months": 2},
            {"type": "perishable", "sku": "SKU-202", "name": "Organic Milk", "price": 4.5, "supplier_code": "SUP-02", "exp_date": str(date.today())},
            {"type": "standard", "sku": "SKU-303", "name": "A4 Copier Paper", "price": 12.0, "supplier_code": "SUP-03"}
        ]
        with open(products_file, "w", encoding="utf-8") as f:
            json.dump(prods, f, indent=2)

    # Sample Inventory
    inv_file = os.path.join(DATA_DIR, "inventory.csv")
    if not os.path.exists(inv_file):
        with open(inv_file, "w", encoding="utf-8", newline="") as f:
            f.write("sku,quantity\nSKU-101,8\nSKU-202,3\nSKU-303,25\n")

def load_suppliers():
    path = os.path.join(DATA_DIR, "suppliers.json")
    suppliers = {}
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data:
                    suppliers[item["supplier_code"]] = Supplier(
                        item["supplier_code"], item["name"], item["lead_time"]
                    )
        except (json.JSONDecodeError, PermissionError) as e:
            print(f"[Error loading suppliers]: {e}")
    return suppliers

def load_products():
    path = os.path.join(DATA_DIR, "products.json")
    products = {}
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data:
                    ptype = item.get("type")
                    sku = item["sku"]
                    name = item["name"]
                    price = item["price"]
                    sup = item["supplier_code"]

                    if ptype == "perishable":
                        products[sku] = PerishableProduct(sku, name, price, sup, item["exp_date"])
                    elif ptype == "electronic":
                        products[sku] = ElectronicProduct(sku, name, price, sup, item["warranty_months"])
                    else:
                        products[sku] = Product(sku, name, price, sup)
        except (json.JSONDecodeError, PermissionError) as e:
            print(f"[Error loading products]: {e}")
    return products

def main():
    init_sample_data()
    
    suppliers = load_suppliers()
    products = load_products()
    inventory = Inventory(filepath=os.path.join(DATA_DIR, "inventory.csv"))
    alert_mgr = AlertManager(inventory, products, suppliers)
    
    # Initialize local AI model client
    print("Initializing local AI model (MLX)...")
    try:
        ai_client = AI()
        assistant = ReorderAssistant(ai_client)
    except Exception as e:
        print(f"[Notice]: AI model failed to load locally ({e}). Assistant will use offline fallback mode.")
        assistant = None

    while True:
        print("\n==============================================")
        print(" INVENTORY MANAGEMENT & AI RAG ASSISTANT")
        print("==============================================")
        print("1. View Inventory Stock Levels")
        print("2. Add Inventory Stock of Product")
        print("3. Remove Inventory Stock of Product")
        print("4. Generate Sorted Low-Stock & Reorder Report")
        print("5. Ask AI Reorder Assistant")
        print("6. Clear previous terminal output")
        print("7. Run Project Tests")
        print("8. Add a new product")
        print("9. Add a new supplier")
        print("10. Exit")
        
        choice = input("Enter choice (1-10): ").strip()
        
        try:
            if choice == "1":
                print("\n--- Current Inventory ---")
                print(f"{'SKU':<10} | {'Name':<20} | {'Quantity':<10} | {'Supplier':<22}")
                for sku, qty in inventory.stock_levels.items():
                    prod = products.get(sku)
                    name = prod.name if prod else "Unknown Product"
                    supplier = suppliers.get(prod.supplier_code).name if prod else "Unknown Supplier"
                    print("-" * 78)
                    print(f"{sku:<10} | {name:<20} | {qty:<10} | {supplier:<22}")

            elif choice == "2":
                sku = input("Enter SKU: ").strip().upper()
                if sku not in products:
                    raise UnknownProductError(f"SKU '{sku}' does not exist in product catalogue.")
                qty_str = input("Enter quantity to add: ").strip()
                if not qty_str.isdigit():
                    raise ValidationError("Quantity must be a positive integer.")
                inventory.stock_in(sku, int(qty_str))
                print(f"Successfully added stock for {sku}.")

            elif choice == "3":
                sku = input("Enter SKU: ").strip().upper()
                if sku not in products:
                    raise UnknownProductError(f"SKU '{sku}' does not exist in product catalogue.")
                qty_str = input("Enter quantity to remove: ").strip()
                if not qty_str.isdigit():
                    raise ValidationError("Quantity must be a positive integer.")
                qty = int(qty_str)
                if inventory.get_level(sku) < qty:
                    raise OutOfStockError(f"Cannot remove {qty}. Available stock is {inventory.get_level(sku)}.")
                inventory.stock_out(sku, qty)
                print(f"Successfully removed stock for {sku}.")

            elif choice == "4":
                print("\n--- Reorder & Alert Report ---")
                report = alert_mgr.generate_reorder_report()
                if not report:
                    print("All stock levels are healthy. No items require reordering.")
                else:
                    # Sort report items using our hand-written Merge Sort algorithm by reorder quantity descending
                    sorted_report = merge_sort(report, key_func=lambda x: -x["reorder_quantity"])
                    for item in sorted_report:
                        print(f"SKU: {item['sku']} | On Hand: {item['stock_on_hand']} | Reorder Qty: {item['reorder_quantity']} | Supplier: {item['supplier_name']} | Reason: {item['reason']}")

            elif choice == "5":
                if not assistant:
                    print("AI Assistant is unavailable.")
                    continue
                question = input("Ask a question about reorders/inventory: ").strip()
                report = alert_mgr.generate_inventory()
                answer, sources = assistant.ask(question, report, id_field="sku")
                print("\n--- AI Reorder Assistant Response ---")
                print(answer)
                print(f"Sources cited: {[s.get('sku') for s in sources]}")

            elif choice == "6":
                print("\033c", end="")

            elif choice == "7":
                result = subprocess.run(["python", "-m", "unittest", "test.py"], capture_output=True, text=True)
                print(result.stdout)
                if result.returncode == 0:
                    print("All tests passed successfully!")
                else:
                    print("Some tests failed.")

            elif choice == "10":
                print("Exiting application. Goodbye!")
                break

            elif choice == "8":  # new product
                ptype = input("Product Type\n1: Perishable\n2: Tech\n3: Standard\nChoice: ").strip()
                if ptype not in ("1", "2", "3"):
                    print("Wrong product type specified.")
                    continue

                sku = input("Enter SKU: ").strip().upper()
                if not sku:
                    raise ValidationError("SKU cannot be empty.")
                if sku in products:
                    raise ValidationError(f"SKU '{sku}' already exists.")

                name = input("Enter product name: ").strip()
                if not name:
                    raise ValidationError("Product name cannot be empty.")

                price_str = input("Enter price: ").strip()
                price = float(price_str)
                if price < 0:
                    raise ValidationError("Price cannot be negative.")
                print(f"Existing supplier codes: {', '.join(suppliers.keys()) or 'None'}")
                supplier_code = input("Enter supplier code: ").strip().upper()
                if supplier_code not in suppliers:
                    raise ValidationError(f"Supplier '{supplier_code}' does not exist. Add the supplier first.")

                if ptype == "1":
                    exp_date = input("Enter expiration date (YYYY-MM-DD): ").strip()
                    new_product = PerishableProduct(sku, name, price, supplier_code, exp_date)
                elif ptype == "2":
                    warranty_str = input("Enter warranty (months): ").strip()
                    if not warranty_str.isdigit():
                        raise ValidationError("Warranty months must be a non-negative integer.")
                    new_product = ElectronicProduct(sku, name, price, supplier_code, int(warranty_str))
                else:
                    new_product = Product(sku, name, price, supplier_code)

                products[sku] = new_product
                suppliers[supplier_code].add_product(new_product)

                # Ensure SKU exists in inventory tracking
                if sku not in inventory.stock_levels:
                    inventory.stock_levels[sku] = 0
                    inventory.save_inventory()

                # Persist to data/products.json
                products_path = os.path.join(DATA_DIR, "products.json")
                with open(products_path, "w", encoding="utf-8") as f:
                    json.dump([p.to_dict() for p in products.values()], f, indent=2)

                print(f"Added product '{name}' ({sku}).")

            elif choice == "9":  # new supplier
                supplier_code = input("Enter supplier code (e.g., SUP-04): ").strip().upper()
                if not supplier_code:
                    raise ValidationError("Supplier code cannot be empty.")
                if supplier_code in suppliers:
                    raise ValidationError(f"Supplier '{supplier_code}' already exists.")

                name = input("Enter supplier name: ").strip()
                if not name:
                    raise ValidationError("Supplier name cannot be empty.")

                lead_time_str = input("Enter lead time (days): ").strip()
                if not lead_time_str.isdigit() or int(lead_time_str) <= 0:
                    raise ValidationError("Lead time must be a positive integer.")

                new_supplier = Supplier(supplier_code, name, int(lead_time_str))
                suppliers[supplier_code] = new_supplier

                # Persist to data/suppliers.json
                suppliers_path = os.path.join(DATA_DIR, "suppliers.json")
                with open(suppliers_path, "w", encoding="utf-8") as f:
                    json.dump([s.to_dict() for s in suppliers.values()], f, indent=2)

                print(f"Added supplier '{name}' ({supplier_code}).")

            else:
                print("Invalid choice. Please enter a number between 1 and 10.")

        except (UnknownProductError, OutOfStockError, ValidationError, ValueError, FileNotFoundError, PermissionError) as e:
            print(f"[Error Handled]: {e}")
        except Exception as e:
            print(f"[Unexpected Error]: {e}")

if __name__ == "__main__":
    main()