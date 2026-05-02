import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app

app = create_app()

if __name__ == '__main__':
    from waitress import serve
    print('=' * 50)
    print('Lab Reservation System Backend')
    print('=' * 50)
    print('Server starting on http://127.0.0.1:5000')
    print('Press Ctrl+C to stop')
    print('=' * 50)
    serve(app, host='127.0.0.1', port=5000, threads=4)
