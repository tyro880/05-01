import requests
import json

BASE_URL = 'http://127.0.0.1:5000'

def test_health():
    print('Testing /api/health...')
    try:
        r = requests.get(f'{BASE_URL}/api/health', timeout=5)
        print(f'  Status: {r.status_code}')
        print(f'  Response: {r.text}')
        return r.status_code == 200
    except Exception as e:
        print(f'  FAILED: {e}')
        return False

def test_login():
    print('')
    print('Testing /api/auth/login...')
    data = {
        'username': 'admin',
        'password': 'admin123'
    }
    try:
        r = requests.post(f'{BASE_URL}/api/auth/login', json=data, timeout=5)
        print(f'  Status: {r.status_code}')
        print(f'  Response: {json.dumps(r.json(), indent=2, ensure_ascii=False)}')
        if r.status_code == 200:
            result = r.json()
            token = result.get('access_token')
            print('')
            print('SUCCESS: Login successful!')
            print(f'  Token: {token[:50]}...')
            return token
        else:
            return None
    except Exception as e:
        print(f'  FAILED: {e}')
        return None

def test_devices(token):
    print('')
    print('Testing /api/devices (with auth)...')
    headers = {'Authorization': f'Bearer {token}'}
    try:
        r = requests.get(f'{BASE_URL}/api/devices', headers=headers, timeout=5)
        print(f'  Status: {r.status_code}')
        devices = r.json()
        print(f'  Devices count: {len(devices)}')
        for d in devices:
            print(f'    - {d["name"]} ({d["model"]})')
        return r.status_code == 200
    except Exception as e:
        print(f'  FAILED: {e}')
        return False

if __name__ == '__main__':
    print('=' * 50)
    print('Testing Backend API')
    print('=' * 50)
    
    if test_health():
        token = test_login()
        if token:
            test_devices(token)
    else:
        print('')
        print('Server is not responding. Is it running?')
