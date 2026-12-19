# Inventory Management System

## Project Overview
A console-based Inventory Management System developed using Python and MySQL. It helps manage product details, monitor stock levels, record sales transactions, and generate sales reports.

## Technologies Used
- Python
- MySQL
- MySQL Connector
- CSV

## Features
1. Add Product
2. View Products
3. Search Product
4. Update Product
5. Delete Product
6. Sell Product
7. Low Stock Alert
8. Sales History
9. Sales Report
10. Export Sales Report to CSV
11. Search Products by Category

## Database
MySQL is used to store product information, sales transactions, and sales details.

## How to Run

1. Install Python.
2. Install MySQL Server.
3. Install the required Python package:

   `pip install -r requirements.txt`

4. Create the database and tables using `database.sql`.
5. Configure your local database credentials in `main.py`.
6. Run the application:

   `python main.py`

## Output
The application displays inventory details, sales history, stock alerts, and sales reports through the terminal. Sales reports can also be exported to CSV format.