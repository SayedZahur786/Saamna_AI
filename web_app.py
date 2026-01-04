import os
import shutil
import uuid
import base64
import time
import threading
import io
import numpy as np
from PIL import Image
import cv2
from flask import Flask, render_template, request, redirect, url_for, Response, stream_with_context
from deepface import DeepFace
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from google.oauth2.credentials import Credentials

from dotenv import load_dotenv
import pillow_heif

pillow_heif.register_heif_opener()

load_dotenv()

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

def get_folder_id(url):
    """Extracts folder ID from Google Drive URL."""
    # Typical format: https://drive.google.com/drive/folders/1fHter4XHXdhfSRaWFKnKGMbs5Jdfm0rE?hl=en
    try:
        if "folders/" in url:
            return url.split("folders/")[1].split("?")[0]
        elif "id=" in url:
            return url.split("id=")[1].split("&")[0]
        else:
            return url # Assume it is the ID
    except:
        return None

import json

import time
import random

def make_drive_request(request_func, *args, **kwargs):
    """
    Helper to make Drive API requests with exponential backoff for 403 errors.
    """
    max_retries = 5
    base_delay = 1
    
    for attempt in range(max_retries):
        try:
            return request_func(*args, **kwargs)
        except Exception as e:
            error_str = str(e)
            if "403" in error_str and "Forbidden" in error_str:
                if attempt < max_retries - 1:
                    delay = (base_delay * (2 ** attempt)) + (random.random() * 0.5)
                    print(f"Rate limit hit. Retrying in {delay:.2f}s...")
                    time.sleep(delay)
                    continue
            raise e

import requests

import concurrent.futures

def process_single_file(service, file_item, face_img_path):
    """
    Helper function to process a single file: download (bypass), decode, and verify.
    Returns match_data if verified, or None.
    """
    file_id = file_item['id']
    file_name = file_item['name']
    view_link = file_item.get('webViewLink', '#')
    download_link = file_item.get('webContentLink', '#')
    thumbnail_link = file_item.get('thumbnailLink')

    if not thumbnail_link:
        return None

    try:
        # RATE LIMIT BYPASS: Use thumbnailLink with size modification
        # Replace default size (e.g., =s220) with =s1000 (enough for face rec, 9x faster than s3000)
        high_res_link = thumbnail_link.replace('=s220', '=s1000')
        
        # Download using standard requests
        response = requests.get(high_res_link, stream=True, timeout=15)
        if response.status_code != 200:
            return None
            
        fh = io.BytesIO(response.content)
        
        # Convert to Numpy Array
        pil_img = Image.open(fh)
        img_np = np.array(pil_img)
        
        if img_np.shape[2] == 4:
            img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGBA2BGR)
        else:
            img_bgr = cv2.cvtColor(img_np, cv2.COLOR_RGB2BGR)
        
        # Verify face
        # OPTIMIZED: ArcFace + RetinaFace
        try:
            result = DeepFace.verify(
                img1_path=face_img_path, 
                img2_path=img_bgr, 
                enforce_detection=True, 
                model_name="ArcFace",
                detector_backend="retinaface"
            )
            
            if result['verified']:
                # Convert in-memory image to base64 for display
                buffered = io.BytesIO()
                pil_img.save(buffered, format="JPEG")
                encoded_string = base64.b64encode(buffered.getvalue()).decode('utf-8')
                
                return {
                    'type': 'match',
                    'image': f"data:image/jpeg;base64,{encoded_string}",
                    'filename': file_name,
                    'view_link': view_link,
                    'download_link': download_link
                }
                
        except ValueError:
            # No face detected
            pass
            
    except Exception as e:
        print(f"Error processing {file_name}: {e}")
    
    return None

def process_drive_stream(api_key, folder_id, face_img_path):
    """
    Generator that streams files from Drive API, processes them in PARALLEL, and yields SSE events.
    """
    try:
        # Build Drive Service using API Key
        service = build('drive', 'v3', developerKey=api_key)
        
        # Initial status
        yield f"data: {json.dumps({'type': 'status', 'message': 'Connected to Drive (Parallel Mode)', 'progress': 5})}\n\n"
        
        # List files in the folder
        page_token = None
        total_files_checked = 0
        
        while True:
            # Query to list files in the specific folder
            query = f"'{folder_id}' in parents and trashed = false and mimeType contains 'image/'"
            
            # Request webViewLink (view), webContentLink (download), AND thumbnailLink (for bypass)
            results = make_drive_request(
                service.files().list(
                    q=query,
                    pageSize=10, 
                    fields="nextPageToken, files(id, name, webViewLink, webContentLink, thumbnailLink)",
                    pageToken=page_token
                ).execute
            )
            
            items = results.get('files', [])
            
            if not items and not page_token and total_files_checked == 0:
                 yield f"data: {json.dumps({'type': 'error', 'message': 'No files found. Check if folder is Public.'})}\n\n"
                 break

            yield f"data: {json.dumps({'type': 'status', 'message': f'Processing batch of {len(items)} images...', 'progress': 10 + (total_files_checked % 80)})}\n\n"

            # SEQUENTIAL PROCESSING (Stability Fix)
            # Parallelism with RetinaFace/TF causes hanging and socket errors on Windows.
            # We revert to sequential processing for reliability.
            for item in items:
                file_name = item['name']
                yield f"data: {json.dumps({'type': 'status', 'message': f'Checked {file_name}', 'progress': 10 + (total_files_checked % 80)})}\n\n"
                
                try:
                    match_data = process_single_file(service, item, face_img_path)
                    if match_data:
                        yield f"data: {json.dumps(match_data)}\n\n"
                except Exception as exc:
                    print(f'{file_name} generated an exception: {exc}')
                
                total_files_checked += 1
            
            page_token = results.get('nextPageToken')
            if not page_token:
                break
        
        yield f"data: {json.dumps({'type': 'done', 'message': 'Scan Complete', 'total': total_files_checked})}\n\n"
                
    except Exception as e:
        print(f"Drive API Error: {e}")
        yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"

@app.route('/process', methods=['POST'])
def process():
    if 'file' not in request.files or 'drive_link' not in request.form:
        return "Missing file or link", 400
    
    file = request.files['file']
    drive_link = request.form['drive_link']
    api_key = os.getenv('GOOGLE_API_KEY') # Securely from env
    
    if not api_key:
        return "API Key not configured", 500
    
    if file.filename == '':
        return "No selected file", 400

    folder_id = get_folder_id(drive_link)
    if not folder_id:
        return "Invalid Drive Link", 400

    # Create session paths
    session_id = str(uuid.uuid4())
    session_upload_path = os.path.join(UPLOAD_FOLDER, session_id)
    os.makedirs(session_upload_path, exist_ok=True)

    face_img_path = os.path.join(session_upload_path, file.filename)
    file.save(face_img_path)

    def generate():
        yield from process_drive_stream(api_key, folder_id, face_img_path)
        
        # Cleanup
        try:
            shutil.rmtree(session_upload_path)
        except Exception as e:
            print(f"Cleanup error: {e}")

    return Response(stream_with_context(generate()), mimetype='text/event-stream')

if __name__ == '__main__':
    # host='0.0.0.0' is required for Colab/Docker containers to be accessible
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, threaded=True, host='0.0.0.0', port=port)
