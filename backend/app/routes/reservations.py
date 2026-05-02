from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from app import db
from app.models import Reservation, User, Device

reservations_bp = Blueprint('reservations', __name__)

def is_admin(user_id):
    user = User.query.get(user_id)
    return user and user.role == 'admin'

@reservations_bp.route('', methods=['GET'])
@jwt_required()
def get_reservations():
    user_id = get_jwt_identity()
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({'message': '无效的用户身份'}), 401
    
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'message': '用户不存在'}), 404
    
    if user.role == 'admin':
        reservations = Reservation.query.all()
    else:
        reservations = Reservation.query.filter_by(user_id=user_id).all()
    
    return jsonify([r.to_dict() for r in reservations]), 200

@reservations_bp.route('/<int:reservation_id>', methods=['GET'])
@jwt_required()
def get_reservation(reservation_id):
    user_id = get_jwt_identity()
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({'message': '无效的用户身份'}), 401
    
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'message': '用户不存在'}), 404
    
    reservation = Reservation.query.get(reservation_id)
    if not reservation:
        return jsonify({'message': '预约不存在'}), 404
    
    if user.role != 'admin' and reservation.user_id != user_id:
        return jsonify({'message': '权限不足'}), 403
    
    return jsonify(reservation.to_dict()), 200

@reservations_bp.route('', methods=['POST'])
@jwt_required()
def create_reservation():
    user_id = get_jwt_identity()
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({'message': '无效的用户身份'}), 401
    
    data = request.get_json()
    
    if not data or not data.get('device_id') or not data.get('date') or not data.get('time_slot'):
        return jsonify({'message': '缺少必要字段'}), 400
    
    device = Device.query.get(data['device_id'])
    if not device:
        return jsonify({'message': '设备不存在'}), 404
    
    if device.status != 'available':
        return jsonify({'message': '设备当前不可用'}), 400
    
    try:
        reservation_date = datetime.strptime(data['date'], '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'message': '日期格式错误，应为 YYYY-MM-DD'}), 400
    
    existing = Reservation.query.filter_by(
        device_id=data['device_id'],
        date=reservation_date,
        time_slot=data['time_slot']
    ).filter(Reservation.status != 'cancelled').first()
    
    if existing:
        return jsonify({'message': '该时段已被预约'}), 400
    
    reservation = Reservation(
        user_id=user_id,
        device_id=data['device_id'],
        date=reservation_date,
        time_slot=data['time_slot'],
        purpose=data.get('purpose'),
        status='approved'
    )
    
    db.session.add(reservation)
    db.session.commit()
    
    return jsonify({
        'message': '预约成功',
        'reservation': reservation.to_dict()
    }), 201

@reservations_bp.route('/<int:reservation_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_reservation(reservation_id):
    user_id = get_jwt_identity()
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return jsonify({'message': '无效的用户身份'}), 401
    
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'message': '用户不存在'}), 404
    
    reservation = Reservation.query.get(reservation_id)
    if not reservation:
        return jsonify({'message': '预约不存在'}), 404
    
    if user.role != 'admin' and reservation.user_id != user_id:
        return jsonify({'message': '权限不足'}), 403
    
    if reservation.status == 'cancelled':
        return jsonify({'message': '预约已取消'}), 400
    
    reservation.status = 'cancelled'
    db.session.commit()
    
    return jsonify({
        'message': '预约已取消',
        'reservation': reservation.to_dict()
    }), 200
