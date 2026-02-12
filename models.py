from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    total_time = db.Column(db.String(50))
    delivery_date = db.Column(db.Date)  # 配送日期
    created_at = db.Column(db.DateTime, default=datetime.now)
    items = db.relationship('OrderItem', backref='order', lazy=True)

class OrderItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'))
    dish_id = db.Column(db.Integer)
    dish_title = db.Column(db.String(100))
    dish_image = db.Column(db.String(200))
    dish_time = db.Column(db.String(50))
    quantity = db.Column(db.Integer)
