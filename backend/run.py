from app import create_app, db
from app.models import User, Device, Reservation

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Device': Device, 'Reservation': Reservation}

@app.route('/api/health', methods=['GET'])
def health_check():
    from flask import jsonify
    return jsonify({'status': 'ok', 'message': 'Server is running'})

def safe_print(msg):
    try:
        print(msg)
    except:
        pass

def init_db():
    with app.app_context():
        db.create_all()
        if not User.query.filter_by(username='admin').first():
            admin = User(
                username='admin',
                name='系统管理员',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            
            sample_devices = [
                Device(name='显微镜', model='Olympus CX33', location='实验室A区1号台', status='available'),
                Device(name='离心机', model='Eppendorf 5810R', location='实验室A区2号台', status='available'),
                Device(name='分光光度计', model='Thermo NanoDrop', location='实验室B区1号台', status='available'),
                Device(name='PCR仪', model='Bio-Rad T100', location='实验室B区2号台', status='available'),
            ]
            for device in sample_devices:
                db.session.add(device)
            
            db.session.commit()
            safe_print('Database initialized. Admin: admin / admin123')
        else:
            safe_print('Database exists, skipping initialization')

if __name__ == '__main__':
    init_db()
    safe_print('Starting Flask server on http://127.0.0.1:5000')
    app.run(debug=False, use_reloader=False, host='127.0.0.1', port=5000, threaded=True)
