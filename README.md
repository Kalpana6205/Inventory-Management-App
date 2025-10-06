# Inventory Management Web Application (Flask)

Simple Flask-based Inventory Management application that tracks Products, Locations (Warehouses)
and Product Movements (in/out/transfers). Includes CRUD for each model and a report that
shows balance quantity per product per location.

## Features
- Add / Edit / View Products
- Add / Edit / View Locations
- Add / Edit / View Product Movements (in / out / transfer)
- Report: balance quantity per product per location
- Sample seed data included (creates 4 products, 4 locations, 20 movements)

## Requirements
- Python 3.10+
- Flask
- Flask SQLAlchemy

Install dependencies:
```
pip install -r requirements.txt
```

Run:
```
python app.py
```
Open http://127.0.0.1:5000

## Project structure
- app.py            # single-file Flask application (models + routes)
- seed_data.py      # script to create sample data
- templates/        # HTML templates (Bootstrap 5)
- static/           # optional static assets
- requirements.txt
