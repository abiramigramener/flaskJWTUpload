from flask import Flask, request, jsonify, send_from_directory
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from models import db, User, File
from utils import hash_password, check_password, allowed_file, save_file, UPLOAD_FOLDER
from middleware import RequestLoggerMiddleware
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['JWT_SECRET_KEY'] = 'super-secret-key'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100 MB limit
db.init_app(app)
jwt = JWTManager(app)
app.wsgi_app = RequestLoggerMiddleware(app.wsgi_app)

# Initialize database tables
with app.app_context():
    db.create_all()

# ----------------- AUTH -----------------
@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "User already exists"}), 400
    new_user = User(username=username, password=hash_password(password))
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message": "User created successfully"}), 201

@app.route('/login', methods=['POST'])
def login():
    data = request.form if request.form else request.get_json()
    username = data.get('username')
    password = data.get('password')
    user = User.query.filter_by(username=username).first()
    if not user or not check_password(password, user.password):
        return jsonify({"error": "Invalid credentials"}), 401
    token = create_access_token(identity=username)
    return jsonify({"access_token": token})

# ----------------- CRUD USER -----------------
@app.route('/user/<int:user_id>', methods=['GET'])
@jwt_required()
def get_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"id": user.id, "username": user.username})

@app.route('/user/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    data = request.get_json()
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    user.username = data.get('username', user.username)
    db.session.commit()
    return jsonify({"message": "User updated successfully"})

@app.route('/user/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify({"error": "User not found"}), 404
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "User deleted successfully"})

# ----------------- PROTECTED GET -----------------
@app.route('/profile', methods=['GET'])
@jwt_required()
def profile():
    current_user = get_jwt_identity()
    query_param = request.args.get('info', 'default info')
    return jsonify({
        "message": f"Hello {current_user}, you accessed a protected endpoint!",
        "query_param": query_param
    })

# ----------------- FILE UPLOAD -----------------
@app.route('/upload', methods=['POST'])
@jwt_required()
def upload_file():
    current_user = get_jwt_identity()

    print("🔹 Incoming upload request")

    if 'file' not in request.files:
        print("❌ No file in request")
        return jsonify({"error": "No file part"}), 400

    file = request.files['file']

    print("📂 File received:", file.filename)

    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400

    if not allowed_file(file.filename):
        print("❌ File type not allowed")
        return jsonify({"error": "File type not allowed"}), 400

    filename, filepath = save_file(file, current_user)

    # ✅ Save in DB
    new_file = File(
        filename=filename,
        filepath=filepath,
        uploader=current_user
    )

    db.session.add(new_file)
    db.session.commit()

    print("✅ File saved in DB")

    return jsonify({
        "message": "File uploaded successfully",
        "filename": filename,
        "path": filepath
    })

# ----------------- LIST FILES -----------------
@app.route('/files', methods=['GET'])
@jwt_required()
def list_files():
    files = File.query.all()
    return jsonify([{"id": f.id, "filename": f.filename, "uploader": f.uploader} for f in files])

# ----------------- DOWNLOAD FILE -----------------
@app.route('/download/<int:file_id>', methods=['GET'])
@jwt_required()
def download_file(file_id):
    f = File.query.get(file_id)
    if not f:
        return jsonify({"error": "File not found"}), 404
    return send_from_directory(UPLOAD_FOLDER, f.filename, as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)