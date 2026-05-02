import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print('Testing imports...')
try:
    from app import create_app, db
    print('  - app import OK')
except Exception as e:
    print(f'  - app import FAILED: {e}')
    sys.exit(1)

try:
    from app.models import User, Device, Reservation
    print('  - models import OK')
except Exception as e:
    print(f'  - models import FAILED: {e}')
    sys.exit(1)

print('Creating app...')
try:
    app = create_app()
    print('  - app created OK')
except Exception as e:
    print(f'  - app create FAILED: {e}')
    sys.exit(1)

print('Initializing DB...')
try:
    with app.app_context():
        db.create_all()
        print('  - tables created OK')
        
        admin = User.query.filter_by(username='admin').first()
        if admin:
            print(f'  - admin user exists: {admin.username}')
        else:
            print('  - admin user not found (will be created on first run)')
except Exception as e:
    print(f'  - DB init FAILED: {e}')
    import traceback
    traceback.print_exc()
    sys.exit(1)

print('')
print('All tests passed! Ready to start server.')
