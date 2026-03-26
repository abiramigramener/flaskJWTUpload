import bcrypt
import os
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = r"D:/project/flask/uploads"

# ✅ Add ALL supported types
ALLOWED_EXTENSIONS = {
    'png', 'jpg', 'jpeg', 'gif',   # images
    'mp4', 'avi', 'mov',           # videos
    'pdf',                         # pdf
    'xlsx', 'xls', 'csv'           # excel
}

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

def check_password(password, hashed):
    return bcrypt.checkpw(password.encode('utf-8'), hashed)

def allowed_file(filename):
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    print("📁 File extension:", ext)  # DEBUG
    return ext in ALLOWED_EXTENSIONS

def save_file(file, username):
    if not os.path.exists(UPLOAD_FOLDER):
        os.makedirs(UPLOAD_FOLDER)

    filename = secure_filename(file.filename)

    # ✅ Avoid overwrite (important)
    base, ext = os.path.splitext(filename)
    counter = 1
    filepath = os.path.join(UPLOAD_FOLDER, filename)

    while os.path.exists(filepath):
        filename = f"{base}_{counter}{ext}"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        counter += 1

    file.save(filepath)

    print("✅ Saved file at:", filepath)  # DEBUG

    return filename, filepath