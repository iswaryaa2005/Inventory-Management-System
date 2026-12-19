
import mysql.connector
import csv
import os
from dotenv import load_dotenv

load_dotenv()
from decimal import Decimal


class InventoryManagement:

    def __init__(self):
        self.db = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )
        self.cursor = self.db.cursor()

    def add_product(self):
        print("\n========== ADD PRODUCT ==========")

        try:
            name = input("Enter Product Name: ")
            category = input("Enter Category: ")
            price = Decimal(input("Enter Price: "))
            quantity = int(input("Enter Quantity: "))
            low_stock_limit = int(input("Enter Low Stock Limit: "))

            if not name.strip() or price <= 0 or quantity < 0 or low_stock_limit < 0:
                print("Please enter valid product details.")
                return

            query = """
                INSERT INTO products
                (product_name, category, price, quantity, low_stock_limit)
                VALUES (%s, %s, %s, %s, %s)
            """

            values = (name, category, price, quantity, low_stock_limit)

            self.cursor.execute(query, values)
            self.db.commit()

            print("Product added successfully!")

        except (ValueError, ArithmeticError):
            print("Please enter valid numeric values.")

        except mysql.connector.Error as error:
            self.db.rollback()
            print("Database Error:", error)

    def view_products(self):
        print("\n========== PRODUCT LIST ==========")

        try:
            self.cursor.execute("SELECT * FROM products")
            products = self.cursor.fetchall()

            if not products:
                print("No products available.")
                return

            print("-" * 85)
            print(f"{'ID':<8}{'Name':<20}{'Category':<18}{'Price':<15}{'Quantity':<12}{'Low Limit':<10}")
            print("-" * 85)

            for product in products:
                print(
                    f"{product[0]:<8}"
                    f"{product[1]:<20}"
                    f"{str(product[2] or ''):<18}"
                    f"{str(product[3]):<15}"
                    f"{product[4]:<12}"
                    f"{product[5]:<10}"
                )

            print("-" * 85)

        except mysql.connector.Error as error:
            print("Database Error:", error)

    def search_product(self):
        print("\n========== SEARCH PRODUCT ==========")

        try:
            product_id = int(input("Enter Product ID: "))

            self.cursor.execute(
                "SELECT * FROM products WHERE product_id = %s",
                (product_id,)
            )

            product = self.cursor.fetchone()

            if product:
                print("\nProduct Found!")
                print("Product ID:", product[0])
                print("Product Name:", product[1])
                print("Category:", product[2])
                print("Price: Rs.", product[3])
                print("Quantity:", product[4])
                print("Low Stock Limit:", product[5])
            else:
                print("Product not found!")

        except ValueError:
            print("Please enter a valid product ID.")

        except mysql.connector.Error as error:
            print("Database Error:", error)

    def update_product(self):
        print("\n========== UPDATE PRODUCT ==========")

        try:
            product_id = int(input("Enter Product ID: "))

            self.cursor.execute(
                "SELECT * FROM products WHERE product_id = %s",
                (product_id,)
            )

            product = self.cursor.fetchone()

            if not product:
                print("Product not found!")
                return

            print("Current Price:", product[3])
            print("Current Quantity:", product[4])

            price = Decimal(input("Enter New Price: "))
            quantity = int(input("Enter New Quantity: "))

            if price <= 0 or quantity < 0:
                print("Please enter valid price and quantity.")
                return

            query = """
                UPDATE products
                SET price = %s, quantity = %s
                WHERE product_id = %s
            """

            self.cursor.execute(query, (price, quantity, product_id))
            self.db.commit()

            print("Product updated successfully!")

        except (ValueError, ArithmeticError):
            print("Please enter valid numeric values.")

        except mysql.connector.Error as error:
            self.db.rollback()
            print("Database Error:", error)

    def delete_product(self):
        print("\n========== DELETE PRODUCT ==========")

        try:
            product_id = int(input("Enter Product ID: "))

            self.cursor.execute(
                "SELECT * FROM products WHERE product_id = %s",
                (product_id,)
            )

            product = self.cursor.fetchone()

            if not product:
                print("Product not found!")
                return

            print("Product Name:", product[1])

            confirm = input("Are you sure you want to delete? (yes/no): ").lower()

            if confirm == "yes":
                self.cursor.execute(
                    "DELETE FROM products WHERE product_id = %s",
                    (product_id,)
                )
                self.db.commit()
                print("Product deleted successfully!")
            else:
                print("Delete operation cancelled.")

        except ValueError:
            print("Please enter a valid product ID.")

        except mysql.connector.Error as error:
            self.db.rollback()
            print("Database Error:", error)

    def sell_product(self):
        print("\n========== SELL PRODUCT ==========")

        try:
            product_id = int(input("Enter Product ID: "))
            quantity = int(input("Enter Quantity to Sell: "))

            if product_id <= 0 or quantity <= 0:
                print("Enter valid product ID and quantity.")
                return

            self.cursor.execute(
                """
                SELECT * FROM products
                WHERE product_id = %s
                FOR UPDATE
                """,
                (product_id,)
            )

            product = self.cursor.fetchone()

            if not product:
                self.db.rollback()
                print("Product not found!")
                return

            available_stock = product[4]
            price = product[3]

            if available_stock < quantity:
                self.db.rollback()
                print("Insufficient stock!")
                print("Available Quantity:", available_stock)
                return

            total = price * quantity

            self.cursor.execute(
                "INSERT INTO sales (total_amount) VALUES (%s)",
                (total,)
            )

            sale_id = self.cursor.lastrowid

            self.cursor.execute(
                """
                INSERT INTO sale_items
                (sale_id, product_id, quantity, price)
                VALUES (%s, %s, %s, %s)
                """,
                (sale_id, product_id, quantity, price)
            )

            self.cursor.execute(
                """
                UPDATE products
                SET quantity = quantity - %s
                WHERE product_id = %s
                """,
                (quantity, product_id)
            )

            self.db.commit()

            print("\n========== BILL ==========")
            print("Sale ID:", sale_id)
            print("Product Name:", product[1])
            print("Quantity:", quantity)
            print("Price per Item: Rs.", price)
            print("Total Amount: Rs.", total)
            print("Remaining Stock:", available_stock - quantity)
            print("\nSale completed successfully!")

        except ValueError:
            self.db.rollback()
            print("Please enter valid numeric values.")

        except mysql.connector.Error as error:
            self.db.rollback()
            print("Database Error:", error)

    def low_stock_alert(self):
        print("\n========== LOW STOCK ALERT ==========")

        try:
            query = """
                SELECT product_id, product_name, category,
                       quantity, low_stock_limit
                FROM products
                WHERE quantity <= low_stock_limit
            """

            self.cursor.execute(query)
            products = self.cursor.fetchall()

            if not products:
                print("All products have sufficient stock!")
                return

            print("\nProducts with Low Stock:")
            print("-" * 75)
            print(f"{'ID':<8}{'Name':<20}{'Category':<18}{'Quantity':<12}{'Limit':<10}")
            print("-" * 75)

            for product in products:
                print(
                    f"{product[0]:<8}"
                    f"{product[1]:<20}"
                    f"{str(product[2] or ''):<18}"
                    f"{product[3]:<12}"
                    f"{product[4]:<10}"
                )

            print("-" * 75)
            print("Warning: Please restock these products!")

        except mysql.connector.Error as error:
            print("Database Error:", error)
    
    def sales_history(self):
        print("\n========== SALES HISTORY ==========")

        try:
            query = """
                SELECT
                    s.sale_id,
                    p.product_name,
                    si.quantity,
                    si.price,
                    s.total_amount,
                    s.sale_date
                FROM sales s
                JOIN sale_items si
                    ON s.sale_id = si.sale_id
                JOIN products p
                    ON si.product_id = p.product_id
                ORDER BY s.sale_id DESC
            """

            self.cursor.execute(query)
            sales = self.cursor.fetchall()

            if not sales:
                print("No sales records found!")
                return

            print("-" * 100)
            print(
                f"{'Sale ID':<10}"
                f"{'Product':<20}"
                f"{'Quantity':<12}"
                f"{'Price':<15}"
                f"{'Total':<15}"
                f"{'Date':<20}"
            )
            print("-" * 100)

            for sale in sales:
                print(
                    f"{sale[0]:<10}"
                    f"{sale[1]:<20}"
                    f"{sale[2]:<12}"
                    f"{str(sale[3]):<15}"
                    f"{str(sale[4]):<15}"
                    f"{str(sale[5]):<20}"
                )

            print("-" * 100)

        except mysql.connector.Error as error:
            print("Database Error:", error)

    def close_connection(self):
        self.cursor.close()
        self.db.close()


    def sales_report(self):
        print("\n========== SALES REPORT ==========")

        try:
            self.cursor.execute("""
                SELECT
                    COUNT(*),
                    COALESCE(SUM(total_amount), 0),
                    COALESCE(AVG(total_amount), 0)
                FROM sales
            """)

            report = self.cursor.fetchone()

            self.cursor.execute("""
                SELECT COALESCE(SUM(quantity), 0)
                FROM sale_items
            """)

            total_quantity = self.cursor.fetchone()[0]

            print("\nTotal Number of Sales:", report[0])
            print("Total Products Sold:", total_quantity)
            print("Total Revenue: Rs.", report[1])
            print("Average Sale Amount: Rs. {:.2f}".format(report[2]))

        except mysql.connector.Error as error:
            print("Database Error:", error)

    def export_sales_csv(self):
        print("\n========== EXPORT SALES REPORT ==========")

        try:
            self.cursor.execute("""
                SELECT
                    s.sale_id,
                    s.sale_date,
                    p.product_name,
                    si.quantity,
                    si.price,
                    (si.quantity * si.price) AS total
                FROM sales s
                JOIN sale_items si ON s.sale_id = si.sale_id
                JOIN products p ON si.product_id = p.product_id
                ORDER BY s.sale_id
            """)

            records = self.cursor.fetchall()

            if not records:
                print("No sales records available.")
                return

            with open("sales_report.csv", "w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)

                writer.writerow([
                    "Sale ID",
                    "Sale Date",
                    "Product Name",
                    "Quantity",
                    "Price",
                    "Total Amount"
                ])

                writer.writerows(records)

            print("Sales report exported successfully!")
            print("File Name: sales_report.csv")

        except (mysql.connector.Error, OSError) as error:
            print("Error:", error)

    def search_by_category(self):
        print("\n========== SEARCH BY CATEGORY ==========")

        category = input("Enter category: ").strip()

        try:
            self.cursor.execute(
                "SELECT * FROM products WHERE category = %s",
                (category,)
            )

            products = self.cursor.fetchall()

            if products:
                print("\nProducts in", category)
                print("-" * 85)
                print(f"{'ID':<8}{'Name':<20}{'Category':<18}{'Price':<15}{'Quantity':<10}")
                print("-" * 85)

                for product in products:
                    print(
                        f"{product[0]:<8}"
                        f"{product[1]:<20}"
                        f"{product[2]:<18}"
                        f"{float(product[3]):<15.2f}"
                        f"{product[4]:<10}"
                    )
            else:
                print("No products found in this category.")

        except mysql.connector.Error as error:
            print("Database Error:", error)

def main():

    app = None

    try:
        app = InventoryManagement()

        while True:
            print("\n========== INVENTORY MANAGEMENT SYSTEM ==========")
            print("1. Add Product")
            print("2. View Products")
            print("3. Search Product")
            print("4. Update Product")
            print("5. Delete Product")
            print("6. Sell Product")
            print("7. Low Stock Alert")
            print("8. Sales History")
            print("9. Sales Report")
            print("10. Export Sales Report to CSV")
            print("11. Search Products by Category")
            print("12. Exit")

            choice = input("Enter your choice: ")

            if choice == "1":
                app.add_product()

            elif choice == "2":
                app.view_products()

            elif choice == "3":
                app.search_product()

            elif choice == "4":
                app.update_product()

            elif choice == "5":
                app.delete_product()

            elif choice == "6":
                app.sell_product()

            elif choice == "7":
                app.low_stock_alert()

            elif choice == "8":
                app.sales_history()

            elif choice == "9":
                app.sales_report()

            elif choice == "10":
                app.export_sales_csv()

            elif choice == "11":
                app.search_by_category()

            elif choice == "12":
                print("Thank you for using Inventory Management System!")
                break
            else:
                print("Invalid choice! Please try again.")

    except mysql.connector.Error as error:
        print("Unable to connect to database:", error)

    finally:
        if app is not None:
            app.close_connection()


if __name__ == "__main__":
    main()
