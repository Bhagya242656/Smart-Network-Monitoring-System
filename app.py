from flask import Flask, jsonify, request, render_template, redirect, url_for, session
import sqlite3
import subprocess
import platform
import os
import ipaddress
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY') or os.urandom(24)

USERNAME = os.environ.get('ADMIN_USER', 'admin')
PASSWORD = os.environ.get('ADMIN_PASSWORD', 'admin123')
DEMO_MODE = os.environ.get('DEMO_MODE') == '1'
DB = 'database/network_monitor.db'

def is_private_ip(value):
    try:
        return ipaddress.ip_address(value).is_private
    except ValueError:
        return False

def run_query(sql, params=()):
    connection = sqlite3.connect(DB)
    rows = connection.execute(sql, params).fetchall()
    connection.commit()
    connection.close()
    return rows

def get_all_devices():
    rows = run_query('SELECT id, name, ip_address, status, last_checked FROM devices')
    keys = ['id', 'name', 'ip_address', 'status', 'last_checked']
    return [dict(zip(keys, row)) for row in rows]

def ping_device(ip_address):
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    try:
        result = subprocess.run(['ping', param, '1', ip_address],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
        return result.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        if request.form.get('username') == USERNAME and request.form.get('password') == PASSWORD:
            session['logged_in'] = True
            return redirect(url_for('home'))
        error = 'Invalid username or password'
    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))

@app.route('/')
def home():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    return render_template('index.html', devices=get_all_devices())

@app.before_request
def protect_api():
    if request.path.startswith('/api/') and not session.get('logged_in'):
        return jsonify({'error': 'Unauthorized'}), 401

@app.route('/api/devices')
def api_devices():
    return jsonify(get_all_devices())

@app.route('/api/devices/summary')
def api_devices_summary():
    statuses = [d['status'] for d in get_all_devices()]
    return jsonify({s: statuses.count(s) for s in ('online', 'offline', 'unknown')})

@app.route('/api/devices/add', methods=['POST'])
def api_add_device():
    data = request.get_json()
    name = str(data.get('name') or '').strip()
    ip_address = data.get('ip_address')
    if not (0 < len(name) <= 30 and all(c.isalnum() or c in ' .-_()' for c in name)):
        return jsonify({'error': 'Invalid name'}), 400
    if not is_private_ip(ip_address):
        return jsonify({'error': 'Invalid IP'}), 400
    if DEMO_MODE and len(get_all_devices()) >= 20:
        return jsonify({'error': 'Demo limit reached'}), 403
    run_query('INSERT INTO devices (name, ip_address, status) VALUES (?, ?, ?)',
              (name, ip_address, 'unknown'))
    new_id = run_query('SELECT MAX(id) FROM devices')[0][0]
    session['added'] = session.get('added', []) + [new_id]
    return jsonify({'message': 'Device added successfully'}), 201

@app.route('/api/devices/delete/<int:device_id>', methods=['DELETE'])
def api_delete_device(device_id):
    if DEMO_MODE and device_id not in session.get('added', []):
        return jsonify({'error': 'Sample device'}), 403
    run_query('DELETE FROM devices WHERE id = ?', (device_id,))
    return jsonify({'message': 'Device deleted successfully'})

@app.route('/api/devices/check', methods=['POST'])
def api_check_devices():
    for device in get_all_devices():
        if DEMO_MODE:
            online = device['id'] % 3 != 0
        else:
            online = ping_device(device['ip_address'])
        status = 'online' if online else 'offline'
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        run_query('UPDATE devices SET status = ?, last_checked = ? WHERE id = ?',
                  (status, timestamp, device['id']))
    return jsonify({'message': 'All devices checked successfully'})

@app.route('/api/network/scan', methods=['POST'])
def api_scan_network():
    base_ip = request.get_json().get('base_ip')
    if not is_private_ip(f"{base_ip}.1"):
        return jsonify({'error': 'Invalid network'}), 400
    if DEMO_MODE:
        return jsonify({'found_devices': [f"{base_ip}.{i}" for i in (1, 5, 10)]})
    ips = [f"{base_ip}.{i}" for i in range(1, 255)]
    with ThreadPoolExecutor(max_workers=50) as executor:
        results = list(executor.map(ping_device, ips))
    return jsonify({'found_devices': [ip for ip, online in zip(ips, results) if online]})
    def reset_demo():
    run_query('DELETE FROM devices')
    samples = [('Home Router', '192.168.1.1'),
               ('Office Laptop', '192.168.1.10'),
               ('Printer', '192.168.1.20'),
               ('Phone', '192.168.1.30'),
               ('Google DNS', '8.8.8.8')]
    for name, ip in samples:
        run_query('INSERT INTO devices (name, ip_address, status) VALUES (?, ?, ?)',
                  (name, ip, 'unknown'))

if DEMO_MODE:
    reset_demo()
@app.context_processor
def demo_flag():
    return {'demo_mode': DEMO_MODE}
    
if __name__ == '__main__':
    app.run(debug=False)
