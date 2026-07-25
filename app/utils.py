import os
import uuid

ALLOWED = {'png', 'jpg', 'jpeg'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED


def save_upload(file, upload_folder):
    ext = file.filename.rsplit('.', 1)[1].lower()
    name = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(upload_folder, name)
    file.save(path)
    return name, path
