from app import db, Product, Location, ProductMovement, app
from datetime import datetime, timedelta
import random

def seed():
    db.drop_all()
    db.create_all()
    # Create products
    products = [
        ('P001','Product A'),
        ('P002','Product B'),
        ('P003','Product C'),
        ('P004','Product D'),
    ]
    for pid, name in products:
        db.session.add(Product(product_id=pid, name=name))
    # Locations
    locations = [
        ('L001','Warehouse X'),
        ('L002','Warehouse Y'),
        ('L003','Warehouse Z'),
        ('L004','Store Front'),
    ]
    for lid, name in locations:
        db.session.add(Location(location_id=lid, name=name))
    db.session.commit()

    # Make 20 movements (mix of in, out, transfer)
    movements = []
    base_time = datetime.utcnow()
    for i in range(1,21):
        mid = f'M{i:03d}'
        pid = random.choice(['P001','P002','P003','P004'])
        qty = random.randint(1,20)
        typ = random.choice(['in','out','transfer'])
        if typ == 'in':
            from_loc = None
            to_loc = random.choice(['L001','L002','L003','L004'])
        elif typ == 'out':
            from_loc = random.choice(['L001','L002','L003','L004'])
            to_loc = None
        else:
            from_loc = random.choice(['L001','L002','L003','L004'])
            to_loc = random.choice(['L001','L002','L003','L004'])
            if to_loc == from_loc:
                to_loc = None
        t = base_time + timedelta(minutes=i)
        movements.append(ProductMovement(movement_id=mid, timestamp=t, product_id=pid, qty=qty, from_location=from_loc, to_location=to_loc))
    db.session.add_all(movements)
    db.session.commit()
    print('Seeded database with sample data.')

if __name__ == '__main__':
    with app.app_context():
        seed()
