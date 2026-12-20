from app import app, db, MenuItem

# Tables are created from SQLAlchemy models; starter menu rows are added only once.
ITEMS = [
 ("Classic Smash","Double smashed patty, cheddar, pickles and house sauce.","199.00","🍔"),
 ("Crispy Chicken","Crunchy chicken, lettuce and pepper mayo.","229.00","🍗"),
 ("Loaded Veggie","Veg patty, cheese, tomato, lettuce and onion.","179.00","🥬"),
 ("Cheese Volcano","Juicy burger with extra melted cheese.","249.00","🧀"),
 ("Golden Fries","Crispy salted fries, perfect for sharing.","99.00","🍟")
]
with app.app_context():
    db.create_all()
    for name,description,price,emoji in ITEMS:
        if not MenuItem.query.filter_by(name=name).first():
            db.session.add(MenuItem(name=name,description=description,price=price,emoji=emoji))
    db.session.commit()
    print("Tables created and sample menu inserted.")
