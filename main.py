# app.py
import os
import re
from flask import Flask, request, jsonify, render_template, send_from_directory
from werkzeug.utils import secure_filename
from tasks import create_ad_task
from celery.result import AsyncResult

from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

APP_ROOT = os.path.dirname(os.path.abspath(__file__))
upload_folder = os.path.join(APP_ROOT, "uploads")
output_folder = os.path.join(APP_ROOT, "outputs")
os.makedirs(upload_folder, exist_ok=True)
os.makedirs(output_folder, exist_ok=True)

def create_sub_user(base_folder: str) -> str:
    try:
        all_items = os.listdir(base_folder)
    except OSError:
        print(f"Error: Could not access the directory at '{base_folder}'")
        return None

    existing_numbers = []
    for item_name in all_items:
        full_path = os.path.join(base_folder, item_name)
        if os.path.isdir(full_path) and item_name.startswith("user_"):
            try:
                number = int(item_name.split('_')[1])
                existing_numbers.append(number)
            except (ValueError, IndexError):
                continue
    
    if not existing_numbers:
        next_number = 1
    else:
        last_number = max(existing_numbers)
        next_number = last_number + 1

    new_folder_name = f"user_{next_number}"
    new_folder_path = os.path.join(base_folder, new_folder_name)
    
    os.makedirs(new_folder_path)
    print(f"Successfully created directory: '{new_folder_path}'")
    
    return new_folder_path

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate-ad', methods=['POST'])
def generate_ad_endpoint():
    user_upload_folder = create_sub_user(upload_folder)
    user_output_folder = create_sub_user(output_folder)
    # ... (This function remains exactly the same as before) ...
    # It saves files and calls create_ad_task.delay(...)
    prompt = request.form.get('prompt')
    tagline = request.form.get('tagline')
    ad_format = request.form.get('ad_format')
    logo_file = request.files.get('logo_file')
    product_files = request.files.getlist('product_files')

    if not prompt or not logo_file:
        return jsonify({"error": "Prompt and Logo are required."}), 400

    logo_filename = secure_filename(logo_file.filename)
    logo_path = os.path.join(user_upload_folder, logo_filename)
    logo_file.save(logo_path)

    product_paths = []
    for file in product_files:
        if file and file.filename:
            filename = secure_filename(file.filename)
            path = os.path.join(user_upload_folder, filename)
            file.save(path)
            product_paths.append(path)
    
    if product_paths:
        prod_img_given = True
    else:
        prod_img_given = False        

    task = create_ad_task.delay(prompt, tagline, ad_format, logo_path, product_paths, prod_img_given, user_output_folder)

    return jsonify({
        "message": "Ad generation started!",
        "task_id": task.id
    }), 202


@app.route('/task-status/<task_id>', methods=['GET'])
def task_status_endpoint(task_id):
    # ... (This function also remains the same) ...
    task_result = AsyncResult(task_id)
    if task_result.ready():
        if task_result.successful():
            return jsonify({"status": "SUCCESS", "result": task_result.result})
        else:
            return jsonify({"status": "FAILURE", "error": str(task_result.info)}), 500
    else:
        return jsonify({"status": "PENDING"})


# --- NEW ROUTE TO HANDLE DOWNLOADS ---
@app.route('/outputs/<user_id>/<filename>')
def download_file(user_id, filename):
    """Serves a file from the correct user's output folder for download."""
    user_specific_folder = os.path.join(output_folder, secure_filename(user_id))
    
    print(f"Attempting to serve file: {filename} from directory: {user_specific_folder}")
    # Serve the file directly. The browser will display it in `<img>` tags.
    # The `download` attribute in the HTML `<a>` tag will handle downloads.
    return send_from_directory(user_specific_folder, secure_filename(filename))


if __name__ == '__main__':
    app.run(debug=True)