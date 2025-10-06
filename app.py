from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func
from datetime import datetime
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///inventory.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.secret_key = 'dev-secret'  # change in production

db = SQLAlchemy(app)

# Models
class Product(db.Model):
    product_id = db.Column(db.String, primary_key=True)
    name = db.Column(db.String, nullable=False)

class Location(db.Model):
    location_id = db.Column(db.String, primary_key=True)
    name = db.Column(db.String, nullable=False)

class ProductMovement(db.Model):
    movement_id = db.Column(db.String, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    from_location = db.Column(db.String, db.ForeignKey('location.location_id'), nullable=True)
    to_location = db.Column(db.String, db.ForeignKey('location.location_id'), nullable=True)
    product_id = db.Column(db.String, db.ForeignKey('product.product_id'), nullable=False)
    qty = db.Column(db.Integer, nullable=False)

# Helpers
def calculate_balances():
    # Returns list of tuples (product_name, location_name, qty)
    # Build balances by summing +qty for to_location and -qty for from_location
    balances = {}
    movements = ProductMovement.query.all()
    for m in movements:
        prod = Product.query.get(m.product_id)
        pname = prod.name if prod else m.product_id
        if m.to_location:
            loc = Location.query.get(m.to_location)
            lname = loc.name if loc else m.to_location
            balances.setdefault((pname, lname), 0)
            balances[(pname, lname)] += m.qty
        if m.from_location:
            loc = Location.query.get(m.from_location)
            lname = loc.name if loc else m.from_location
            balances.setdefault((pname, lname), 0)
            balances[(pname, lname)] -= m.qty
    # Convert to list of dicts sorted
    out = []
    for (pname, lname), qty in sorted(balances.items()):
        out.append({'product': pname, 'warehouse': lname, 'qty': qty})
    return out

# Routes - Products
@app.route('/')
def index():
    return redirect(url_for('products'))

@app.route('/products')
def products():
    prods = Product.query.order_by(Product.name).all()
    return render_template('products.html', products=prods)

@app.route('/products/add', methods=['GET','POST'])
def add_product():
    if request.method == 'POST':
        pid = request.form['product_id'].strip()
        name = request.form['name'].strip()
        if not pid or not name:
            flash('Product ID and name required', 'danger')
            return redirect(request.url)
        if Product.query.get(pid):
            flash('Product ID already exists', 'danger')
            return redirect(request.url)
        p = Product(product_id=pid, name=name)
        db.session.add(p); db.session.commit()
        flash('Product added', 'success')
        return redirect(url_for('products'))
    return render_template('product_form.html', action='Add', product=None)

@app.route('/products/edit/<product_id>', methods=['GET','POST'])
def edit_product(product_id):
    p = Product.query.get_or_404(product_id)
    if request.method == 'POST':
        p.name = request.form['name'].strip()
        db.session.commit()
        flash('Product updated', 'success')
        return redirect(url_for('products'))
    return render_template('product_form.html', action='Edit', product=p)

# Locations
@app.route('/locations')
def locations():
    locs = Location.query.order_by(Location.name).all()
    return render_template('locations.html', locations=locs)

@app.route('/locations/add', methods=['GET','POST'])
def add_location():
    if request.method == 'POST':
        lid = request.form['location_id'].strip()
        name = request.form['name'].strip()
        if not lid or not name:
            flash('Location ID and name required', 'danger')
            return redirect(request.url)
        if Location.query.get(lid):
            flash('Location ID already exists', 'danger')
            return redirect(request.url)
        l = Location(location_id=lid, name=name)
        db.session.add(l); db.session.commit()
        flash('Location added', 'success')
        return redirect(url_for('locations'))
    return render_template('location_form.html', action='Add', location=None)

@app.route('/locations/edit/<location_id>', methods=['GET','POST'])
def edit_location(location_id):
    l = Location.query.get_or_404(location_id)
    if request.method == 'POST':
        l.name = request.form['name'].strip()
        db.session.commit()
        flash('Location updated', 'success')
        return redirect(url_for('locations'))
    return render_template('location_form.html', action='Edit', location=l)

# Product Movements
@app.route('/movements')
def movements():
    movs = ProductMovement.query.order_by(ProductMovement.timestamp.desc()).all()
    products = Product.query.order_by(Product.name).all()
    locations = Location.query.order_by(Location.name).all()
    return render_template('movements.html', movements=movs, products=products, locations=locations)

@app.route('/movements/add', methods=['GET','POST'])
def add_movement():
    products = Product.query.order_by(Product.name).all()
    locations = Location.query.order_by(Location.name).all()
    if request.method == 'POST':
        mid = request.form['movement_id'].strip()
        pid = request.form['product_id']
        qty = int(request.form['qty'])
        from_loc = request.form.get('from_location') or None
        to_loc = request.form.get('to_location') or None
        if not mid or not pid or qty<=0:
            flash('Movement ID, product and positive qty required', 'danger')
            return redirect(request.url)
        if ProductMovement.query.get(mid):
            flash('Movement ID already exists', 'danger')
            return redirect(request.url)
        m = ProductMovement(movement_id=mid, product_id=pid, qty=qty, from_location=from_loc, to_location=to_loc)
        db.session.add(m); db.session.commit()
        flash('Movement recorded', 'success')
        return redirect(url_for('movements'))
    return render_template('movement_form.html', action='Add', products=products, locations=locations, movement=None)

@app.route('/movements/edit/<movement_id>', methods=['GET','POST'])
def edit_movement(movement_id):
    m = ProductMovement.query.get_or_404(movement_id)
    products = Product.query.order_by(Product.name).all()
    locations = Location.query.order_by(Location.name).all()
    if request.method == 'POST':
        m.product_id = request.form['product_id']
        m.qty = int(request.form['qty'])
        m.from_location = request.form.get('from_location') or None
        m.to_location = request.form.get('to_location') or None
        db.session.commit()
        flash('Movement updated', 'success')
        return redirect(url_for('movements'))
    return render_template('movement_form.html', action='Edit', products=products, locations=locations, movement=m)

# Report
@app.route('/report')
def report():
    balances = calculate_balances()
    return render_template('report.html', balances=balances)

# Initialize DB helper
def init_db():
    if not os.path.exists('inventory.db'):
        with app.app_context():
            db.create_all()
        print('Database created. Run seed_data.py to add sample data.')


if __name__ == '__main__':
    init_db()
    app.run(debug=True)
