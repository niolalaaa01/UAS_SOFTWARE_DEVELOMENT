from flask import Flask, request, jsonify
import sqlite3
from datetime import datetime, timedelta
from database_utils import register_user, login_user, add_attendance, get_attendance, update_attendance, delete_attendance, setup_database

app = Flask(__name__)

DB_NAME = 'attendance.db'

# Pastikan database diatur saat aplikasi dimulai
# setup_database(DB_NAME)

@app.route('/register', methods=['POST'])
def api_register_user():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'message': 'Nama pengguna dan kata sandi diperlukan'}), 400

    if register_user(username, password, DB_NAME):
        return jsonify({'message': 'Pendaftaran berhasil'}), 201
    else:
        return jsonify({'message': 'Nama pengguna sudah ada'}), 409

@app.route('/login', methods=['POST'])
def api_login_user():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'message': 'Nama pengguna dan kata sandi diperlukan'}), 400

    user_info = login_user(username, password, DB_NAME)
    if user_info:
        return jsonify({'message': 'Login berhasil', 'user': user_info}), 200
    else:
        return jsonify({'message': 'Nama pengguna atau kata sandi tidak valid'}), 401

@app.route('/attendance', methods=['POST'])
def api_add_attendance():
    data = request.get_json()
    user_id = data.get('user_id')
    check_in_time = data.get('check_in_time')
    date = data.get('date')

    if not user_id or not check_in_time or not date:
        return jsonify({'message': 'user_id, check_in_time, dan date diperlukan'}), 400

    attendance_id = add_attendance(user_id, check_in_time, date, DB_NAME)
    if attendance_id:
        return jsonify({'message': 'Absensi berhasil ditambahkan', 'id': attendance_id}), 201
    else:
        return jsonify({'message': 'Gagal menambahkan absensi'}), 500

@app.route('/attendance', methods=['GET'])
def api_get_attendance():
    user_id = request.args.get('user_id', type=int)
    date = request.args.get('date')
    attendance_id = request.args.get('attendance_id', type=int)

    records = get_attendance(attendance_id=attendance_id, user_id=user_id, date=date, db_name=DB_NAME)
    return jsonify(records), 200

@app.route('/attendance/<int:attendance_id>', methods=['PUT'])
def api_update_attendance(attendance_id):
    data = request.get_json()
    check_out_time = data.get('check_out_time')
    status = data.get('status')

    if not check_out_time and not status:
        return jsonify({'message': 'Setidaknya check_out_time atau status diperlukan untuk pembaruan'}), 400

    if update_attendance(attendance_id, check_out_time=check_out_time, status=status, db_name=DB_NAME):
        return jsonify({'message': f'Catatan absensi {attendance_id} berhasil diperbarui'}), 200
    else:
        return jsonify({'message': f'Gagal memperbarui atau catatan absensi {attendance_id} tidak ditemukan'}), 404

@app.route('/attendance/<int:attendance_id>', methods=['DELETE'])
def api_delete_attendance(attendance_id):
    if delete_attendance(attendance_id, DB_NAME):
        return jsonify({'message': f'Catatan absensi {attendance_id} berhasil dihapus'}), 200
    else:
        return jsonify({'message': f'Gagal menghapus atau catatan absensi {attendance_id} tidak ditemukan'}), 404

if __name__ == '__main__':
    # Pastikan database diatur sebelum menjalankan aplikasi
    setup_database(DB_NAME)
    app.run(debug=True, port=5000)
