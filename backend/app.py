from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_migrate import Migrate
from datetime import datetime
import qrcode
import io
import base64
from models import db, User, Baggage, ScanLog, RefreshToken
from auth import token_required, generate_tokens, refresh_access_token, revoke_refresh_token, decode_token
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

CORS(app, origins=["http://localhost:5173"], supports_credentials=True)
db.init_app(app)
migrate = Migrate(app, db)

with app.app_context():
    db.create_all()

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Пользователь уже существует'}), 400
    
    user = User(
        username=data['username'],
        email=data['email']
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify({'message': 'Регистрация успешна'}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Неверные учетные данные'}), 401
    
    access_token, refresh_token = generate_tokens(user.id)
    
    return jsonify({
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role
        }
    }), 200

@app.route('/api/refresh', methods=['POST'])
def refresh():
    data = request.get_json()
    refresh_token = data.get('refresh_token')
    
    if not refresh_token:
        return jsonify({'error': 'Refresh токен не предоставлен'}), 400
    
    new_access_token = refresh_access_token(refresh_token)
    
    if not new_access_token:
        return jsonify({'error': 'Недействительный refresh токен'}), 401
    
    return jsonify({
        'access_token': new_access_token
    }), 200

@app.route('/api/logout', methods=['POST'])
@token_required
def logout(user):
    data = request.get_json()
    refresh_token = data.get('refresh_token')
    
    if refresh_token:
        revoke_refresh_token(refresh_token)
    
    return jsonify({'message': 'Выход выполнен успешно'}), 200

@app.route('/api/validate', methods=['GET'])
@token_required
def validate_token(user):
    return jsonify({
        'valid': True,
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': user.role
        }
    }), 200

@app.route('/api/baggage', methods=['GET'])
@token_required
def get_baggage(user):
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    status = request.args.get('status')
    flight = request.args.get('flight')
    
    query = Baggage.query
    
    if status:
        query = query.filter_by(status=status)
    if flight:
        query = query.filter(Baggage.flight_number.ilike(f'%{flight}%'))
    
    paginated = query.order_by(Baggage.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    items = [{
        'id': b.id,
        'qr_code': b.qr_code,
        'qr_image': b.qr_image,
        'passenger_name': b.passenger_name,
        'flight_number': b.flight_number,
        'weight': b.weight,
        'status': b.status,
        'scanned_by': b.scanned_by,
        'scanned_at': b.scanned_at.isoformat() if b.scanned_at else None,
        'created_at': b.created_at.isoformat()
    } for b in paginated.items]
    
    return jsonify({
        'items': items,
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': page
    }), 200

@app.route('/api/baggage', methods=['POST'])
@token_required
def create_baggage(user):
    data = request.get_json()
    
    qr_data = f"BAG{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{user.id}"
    
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(qr_data)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="black", back_color="white")
    
    buffer = io.BytesIO()
    qr_img.save(buffer, format='PNG')
    qr_base64 = base64.b64encode(buffer.getvalue()).decode()
    qr_image_data = f"data:image/png;base64,{qr_base64}"
    
    baggage = Baggage(
        qr_code=qr_data,
        qr_image=qr_image_data,
        passenger_name=data['passenger_name'],
        flight_number=data['flight_number'],
        weight=data['weight'],
        status='pending'
    )
    
    db.session.add(baggage)
    db.session.commit()
    
    return jsonify({
        'id': baggage.id,
        'qr_code': baggage.qr_code,
        'qr_image': baggage.qr_image
    }), 201

@app.route('/api/baggage/<int:baggage_id>/scan', methods=['POST'])
@token_required
def scan_baggage(user, baggage_id):
    baggage = Baggage.query.get_or_404(baggage_id)
    
    if baggage.status == 'loaded':
        return jsonify({'error': 'Багаж уже загружен'}), 400
    
    baggage.status = 'loaded'
    baggage.scanned_by = user.id
    baggage.scanned_at = datetime.utcnow()
    
    log = ScanLog(
        baggage_id=baggage_id,
        user_id=user.id,
        action='scan'
    )
    
    db.session.add(log)
    db.session.commit()
    
    return jsonify({'message': 'Багаж отсканирован и загружен'}), 200

@app.route('/api/baggage/<int:baggage_id>', methods=['PUT'])
@token_required
def update_baggage(user, baggage_id):
    baggage = Baggage.query.get_or_404(baggage_id)
    data = request.get_json()
    
    baggage.passenger_name = data.get('passenger_name', baggage.passenger_name)
    baggage.flight_number = data.get('flight_number', baggage.flight_number)
    baggage.weight = data.get('weight', baggage.weight)
    
    db.session.commit()
    
    return jsonify({'message': 'Данные обновлены'}), 200

@app.route('/api/baggage/<int:baggage_id>', methods=['DELETE'])
@token_required
def delete_baggage(user, baggage_id):
    baggage = Baggage.query.get_or_404(baggage_id)
    
    ScanLog.query.filter_by(baggage_id=baggage_id).delete()
    db.session.delete(baggage)
    db.session.commit()
    
    return jsonify({'message': 'Багаж удален'}), 200

@app.route('/api/stats', methods=['GET'])
@token_required
def get_stats(user):
    total = Baggage.query.count()
    loaded = Baggage.query.filter_by(status='loaded').count()
    pending = total - loaded
    
    today = datetime.utcnow().date()
    today_loaded = Baggage.query.filter(
        Baggage.scanned_at >= today,
        Baggage.status == 'loaded'
    ).count()
    
    return jsonify({
        'total': total,
        'loaded': loaded,
        'pending': pending,
        'today_loaded': today_loaded
    }), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000)
