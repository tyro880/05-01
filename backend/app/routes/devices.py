from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Device, User

devices_bp = Blueprint('devices', __name__)

def is_admin(user_id):
    try:
        user_id = int(user_id)
    except (ValueError, TypeError):
        return False
    user = User.query.get(user_id)
    return user and user.role == 'admin'

@devices_bp.route('', methods=['GET'])
@jwt_required()
def get_devices():
    try:
        query = Device.query
        
        status_filter = request.args.get('status')
        if status_filter:
            query = query.filter_by(status=status_filter)
        
        devices = query.all()
        return jsonify([device.to_dict() for device in devices]), 200
    except Exception as e:
        return jsonify({'message': f'获取设备列表失败: {str(e)}'}), 500

@devices_bp.route('/<int:device_id>', methods=['GET'])
@jwt_required()
def get_device(device_id):
    try:
        device = Device.query.get(device_id)
        if not device:
            return jsonify({'message': '设备不存在'}), 404
        return jsonify(device.to_dict()), 200
    except Exception as e:
        return jsonify({'message': f'获取设备信息失败: {str(e)}'}), 500

@devices_bp.route('', methods=['POST'])
@jwt_required()
def create_device():
    try:
        user_id = get_jwt_identity()
        if not is_admin(user_id):
            return jsonify({'message': '权限不足'}), 403
        
        try:
            data = request.get_json(silent=True) or {}
        except Exception:
            data = {}
        
        if not data.get('name'):
            return jsonify({'message': '缺少设备名称'}), 400
        
        device = Device(
            name=data['name'],
            model=data.get('model'),
            location=data.get('location'),
            status=data.get('status', 'available')
        )
        
        db.session.add(device)
        db.session.commit()
        
        return jsonify({
            'message': '设备创建成功',
            'device': device.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'创建设备失败: {str(e)}'}), 500

@devices_bp.route('/<int:device_id>', methods=['PUT'])
@jwt_required()
def update_device(device_id):
    try:
        user_id = get_jwt_identity()
        if not is_admin(user_id):
            return jsonify({'message': '权限不足'}), 403
        
        device = Device.query.get(device_id)
        if not device:
            return jsonify({'message': '设备不存在'}), 404
        
        try:
            data = request.get_json(silent=True) or {}
        except Exception:
            data = {}
        
        if data.get('name'):
            device.name = data['name']
        if data.get('model') is not None:
            device.model = data['model']
        if data.get('location') is not None:
            device.location = data['location']
        if data.get('status'):
            device.status = data['status']
        
        db.session.commit()
        
        return jsonify({
            'message': '设备更新成功',
            'device': device.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'更新设备失败: {str(e)}'}), 500

@devices_bp.route('/<int:device_id>', methods=['DELETE'])
@jwt_required()
def delete_device(device_id):
    try:
        user_id = get_jwt_identity()
        if not is_admin(user_id):
            return jsonify({'message': '权限不足'}), 403
        
        device = Device.query.get(device_id)
        if not device:
            return jsonify({'message': '设备不存在'}), 404
        
        db.session.delete(device)
        db.session.commit()
        
        return jsonify({'message': '设备删除成功'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'删除设备失败: {str(e)}'}), 500
