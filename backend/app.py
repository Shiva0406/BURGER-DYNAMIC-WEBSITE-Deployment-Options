from decimal import Decimal
from functools import wraps
from flask import Flask, jsonify, request, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config

db = SQLAlchemy()
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(160), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
class MenuItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.String(255), nullable=False, default="")
    price = db.Column(db.Numeric(10, 2), nullable=False)
    emoji = db.Column(db.String(12), nullable=False, default="🍔")
    available = db.Column(db.Boolean, nullable=False, default=True)
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(30), nullable=False, default="Received")
    created_at = db.Column(db.DateTime, server_default=db.func.now())
class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    menu_item_id = db.Column(db.Integer, db.ForeignKey("menu_item.id"), nullable=False)
    item_name = db.Column(db.String(120), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)

    def user_now():
        uid = session.get("user_id")
        return db.session.get(User, uid) if uid else None
    def login_required(fn):
        @wraps(fn)
        def wrapped(*args, **kwargs):
            if not user_now():
                return jsonify(error="Please log in first."), 401
            return fn(*args, **kwargs)
        return wrapped

    @app.get("/api/health")
    def health():
        db.session.execute(db.text("SELECT 1"))
        return jsonify(status="ok", database="connected")
    @app.get("/api/menu")
    def menu():
        rows = MenuItem.query.filter_by(available=True).order_by(MenuItem.id).all()
        return jsonify(items=[dict(id=x.id,name=x.name,description=x.description,price=float(x.price),emoji=x.emoji) for x in rows])
    @app.post("/api/register")
    def register():
        data=request.get_json(silent=True) or {}
        name=str(data.get("name","")).strip()
        email=str(data.get("email","")).strip().lower()
        password=str(data.get("password",""))
        if not name or "@" not in email or len(password)<8:
            return jsonify(error="Enter your name, a valid email, and a password of at least 8 characters."),400
        if User.query.filter_by(email=email).first():
            return jsonify(error="An account with this email already exists."),409
        user=User(name=name,email=email,password_hash=generate_password_hash(password))
        db.session.add(user);db.session.commit()
        session["user_id"]=user.id
        return jsonify(message="Account created.",user={"id":user.id,"name":user.name}),201
    @app.post("/api/login")
    def login():
        data=request.get_json(silent=True) or {}
        email=str(data.get("email","")).strip().lower()
        user=User.query.filter_by(email=email).first()
        if not user or not check_password_hash(user.password_hash,str(data.get("password",""))):
            return jsonify(error="Email or password is incorrect."),401
        session.clear();session["user_id"]=user.id
        return jsonify(message="Logged in.",user={"id":user.id,"name":user.name})
    @app.post("/api/logout")
    def logout():
        session.clear();return jsonify(message="Logged out.")
    @app.get("/api/me")
    def me():
        user=user_now()
        return jsonify(user={"id":user.id,"name":user.name,"email":user.email} if user else None)
    @app.post("/api/orders")
    @login_required
    def place_order():
        data=request.get_json(silent=True) or {}; lines=data.get("items")
        if not isinstance(lines,list) or not lines:return jsonify(error="Your cart is empty."),400
        validated=[];total=Decimal("0.00")
        for line in lines:
            try:item_id=int(line["menu_item_id"]);qty=int(line["quantity"])
            except (KeyError,TypeError,ValueError):return jsonify(error="Invalid cart item."),400
            if qty<1 or qty>20:return jsonify(error="Quantity must be between 1 and 20."),400
            item=db.session.get(MenuItem,item_id)
            if not item or not item.available:return jsonify(error="A selected item is unavailable."),400
            total+=item.price*qty;validated.append((item,qty))
        order=Order(user_id=session["user_id"],total=total)
        db.session.add(order);db.session.flush()
        for item,qty in validated:
            db.session.add(OrderItem(order_id=order.id,menu_item_id=item.id,item_name=item.name,quantity=qty,unit_price=item.price))
        db.session.commit()
        return jsonify(message="Order placed!",order_id=order.id,total=float(total)),201
    @app.get("/api/orders")
    @login_required
    def orders():
        rows=Order.query.filter_by(user_id=session["user_id"]).order_by(Order.created_at.desc()).all()
        return jsonify(orders=[{"id":o.id,"total":float(o.total),"status":o.status,"created_at":o.created_at.isoformat() if o.created_at else None} for o in rows])
    @app.errorhandler(500)
    def server_error(error):
        db.session.rollback();app.logger.exception("Unhandled server error")
        return jsonify(error="Internal server error. Check application logs."),500
    return app
app=create_app()
