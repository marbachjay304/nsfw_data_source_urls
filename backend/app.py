import base64
from flask import Flask, request, jsonify
from google.cloud import storage, firestore
import requests
import os
import uuid

# Serve frontend static files from the root path
app = Flask(__name__, static_folder='../frontend', static_url_path='')

# Backend configurations
GPU_INFERENCE_URL = os.environ.get("GPU_BACKEND_URL", "http://localhost:5000/generate")
PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "test-project")
BUCKET_NAME = f"{PROJECT_ID}-uncensored-media"

# Setup Google Cloud Clients
storage_client = storage.Client()
db = firestore.Client()

@app.route('/')
def index():
    return app.send_static_file('index.html')

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "API is online and ready to serve."}), 200

@app.route('/generate', methods=['POST'])
def generate_uncensored_content():
    """Proxy request to the GPU backend, bypassing managed AI restrictions."""
    try:
        data = request.json
        prompt = data.get('prompt')

        if not prompt:
            return jsonify({"error": "A prompt is required to generate content."}), 400

        # Send the prompt directly to our GPU VM
        response = requests.post(GPU_INFERENCE_URL, json={"prompt": prompt})
        response.raise_for_status()

        # Assume response contains base64 image data
        result_data = response.json()
        base64_image_data = result_data.get('image_data')

        if base64_image_data:
            # Decode the base64 string to raw binary data
            image_bytes = base64.b64decode(base64_image_data)

            # Save the media to Cloud Storage
            bucket = storage_client.bucket(BUCKET_NAME)
            file_id = f"gen_{uuid.uuid4().hex}.png"
            blob = bucket.blob(file_id)
            blob.upload_from_string(image_bytes, content_type='image/png')

            # Store metadata in Firestore
            doc_ref = db.collection("uncensored_generations").document(file_id)
            doc_ref.set({
                "prompt": prompt,
                "url": f"https://storage.googleapis.com/{BUCKET_NAME}/{file_id}",
                "timestamp": firestore.SERVER_TIMESTAMP
            })

            return jsonify({
                "message": "Content generated successfully.",
                "url": f"https://storage.googleapis.com/{BUCKET_NAME}/{file_id}"
            }), 200

        return jsonify(result_data), 200

    except requests.exceptions.RequestException as e:
         return jsonify({"error": "Failed to communicate with GPU backend."}), 502
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred: {str(e)}"}), 500

if __name__ == "__main__":
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
