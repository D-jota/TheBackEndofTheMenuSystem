from flask import Flask, request, jsonify
from flask_cors import CORS
from models import db, Order, OrderItem
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
CORS(app)
db.init_app(app)

@app.route('/api/orders', methods=['POST'])
def create_order():
    data = request.json
    items = data.get('items', [])
    total_time = data.get('total_time', '0分钟')
    delivery_date_str = data.get('delivery_date')  # 获取配送日期字符串
    
    # 将字符串转换为日期对象
    delivery_date = None
    if delivery_date_str:
        try:
            delivery_date = datetime.strptime(delivery_date_str, '%Y-%m-%d').date()
        except ValueError:
            delivery_date = datetime.now().date()
    else:
        delivery_date = datetime.now().date()
    
    order = Order(total_time=total_time, delivery_date=delivery_date)
    db.session.add(order)
    db.session.flush()
    
    for item in items:
        order_item = OrderItem(
            order_id=order.id,
            dish_id=item.get('id'),
            dish_title=item.get('title'),
            dish_image=item.get('image'),
            dish_time=item.get('time'),
            quantity=item.get('quantity')
        )
        db.session.add(order_item)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'order_id': order.id,
        'message': '订单提交成功'
    })

@app.route('/api/orders', methods=['GET'])
def get_orders():
    date = request.args.get('date')
    query = Order.query
    
    if date:
        query = query.filter(Order.delivery_date == date)
    
    orders = query.order_by(Order.created_at.desc()).all()
    
    result = []
    for order in orders:
        items = [{
            'id': item.dish_id,
            'title': item.dish_title,
            'image': item.dish_image,
            'time': item.dish_time,
            'quantity': item.quantity
        } for item in order.items]
        
        result.append({
            'id': order.id,
            'total_time': order.total_time,
            'delivery_date': order.delivery_date.isoformat() if order.delivery_date else None,
            'created_at': order.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'items': items
        })
    
    return jsonify(result)

@app.route('/api/orders/dates', methods=['GET'])
def get_order_dates():
    dates = db.session.query(
        Order.delivery_date.label('date'),
        db.func.count(Order.id).label('count')
    ).filter(Order.delivery_date.isnot(None)).group_by(Order.delivery_date).all()
    
    return jsonify([{
        'date': str(date[0]),
        'count': date[1]
    } for date in dates])

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
