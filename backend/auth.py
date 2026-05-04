import jwt
import datetime
import secrets
from functools import wraps
from flask import request, jsonify, current_app
from models import User, RefreshToken, db

def generate_tokens(user_id):
    # Access токен (короткоживущий)
    access_payload = {
        'user_id': user_id,
        'type': 'access',
        'exp': datetime.datetime.utcnow() + current_app.config['JWT_ACCESS_TOKEN_EXPIRES'],
        'iat': datetime.datetime.utcnow()
    }
    access_token = jwt.encode(access_payload, current_app.config['JWT_SECRET_KEY'], algorithm='HS256')
    
    # Refresh токен (длинноживущий)
    refresh_payload = {
        'user_id': user_id,
        'type': 'refresh',
        'exp': datetime.datetime.utcnow() + current_app.config['JWT_REFRESH_TOKEN_EXPIRES'],
        'iat': datetime.datetime.utcnow()
    }
    refresh_token = jwt.encode(refresh_payload, current_app.config['JWT_REFRESH_SECRET_KEY'], algorithm='HS256')
    
    # Сохраняем refresh токен в БД
    expires_at = datetime.datetime.utcnow() + current_app.config['JWT_REFRESH_TOKEN_EXPIRES']
    refresh_token_record = RefreshToken(
        user_id=user_id,
        token=refresh_token,
        expires_at=expires_at
    )
    
    # Отзываем старые refresh токены пользователя (опционально)
    RefreshToken.query.filter_by(user_id=user_id, revoked=False).update({'revoked': True})
    
    db.session.add(refresh_token_record)
    db.session.commit()
    
    return access_token, refresh_token

def decode_token(token, is_refresh=False):
    try:
        secret = current_app.config['JWT_REFRESH_SECRET_KEY'] if is_refresh else current_app.config['JWT_SECRET_KEY']
        payload = jwt.decode(token, secret, algorithms=['HS256'])
        
        # Проверяем тип токена
        expected_type = 'refresh' if is_refresh else 'access'
        if payload.get('type') != expected_type:
            return None
            
        return payload['user_id']
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

def refresh_access_token(refresh_token):
    user_id = decode_token(refresh_token, is_refresh=True)
    if not user_id:
        return None
    
    # Проверяем, существует ли токен в БД и не отозван ли он
    token_record = RefreshToken.query.filter_by(
        user_id=user_id,
        token=refresh_token,
        revoked=False
    ).first()
    
    if not token_record:
        return None
    
    # Генерируем новый access токен
    access_payload = {
        'user_id': user_id,
        'type': 'access',
        'exp': datetime.datetime.utcnow() + current_app.config['JWT_ACCESS_TOKEN_EXPIRES'],
        'iat': datetime.datetime.utcnow()
    }
    new_access_token = jwt.encode(access_payload, current_app.config['JWT_SECRET_KEY'], algorithm='HS256')
    
    return new_access_token

def revoke_refresh_token(refresh_token):
    token_record = RefreshToken.query.filter_by(token=refresh_token).first()
    if token_record:
        token_record.revoked = True
        db.session.commit()
        return True
    return False

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            if auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]
        
        if not token:
            return jsonify({'error': 'Токен не предоставлен'}), 401
        
        user_id = decode_token(token)
        if not user_id:
            return jsonify({'error': 'Недействительный или истекший токен'}), 401
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'error': 'Пользователь не найден'}), 401
        
        return f(user, *args, **kwargs)
    
    return decorated
