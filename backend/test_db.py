import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Device

app = create_app()

with app.app_context():
    print('=== Checking Database ===')
    print('')
    
    users = User.query.all()
    print(f'Users count: {len(users)}')
    for u in users:
        print(f'  - id={u.id}, username={u.username}, role={u.role}, name={u.name}')
    
    print('')
    devices = Device.query.all()
    print(f'Devices count: {len(devices)}')
    for d in devices:
        print(f'  - id={d.id}, name={d.name}, model={d.model}')
    
    print('')
    print('=== Testing Password Check ===')
    admin = User.query.filter_by(username='admin').first()
    if admin:
        test_pass = 'admin123'
        result = admin.check_password(test_pass)
        print(f'Password check for "admin123": {result}')
        
        wrong_pass = 'wrongpass'
        result2 = admin.check_password(wrong_pass)
        print(f'Password check for "wrongpass": {result2}')
    else:
        print('ERROR: Admin user not found!')

print('')
print('Done.')
