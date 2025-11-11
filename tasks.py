# tasks.py
import os
import sys 
# import uuid
from celery import Celery
from dotenv import load_dotenv
import pipeline # Import our AI logic
import google.generativeai as genai
load_dotenv()

# Configure Celery
celery = Celery(__name__)
celery.conf.broker_url = os.environ.get("CELERY_BROKER_URL")
celery.conf.result_backend = os.environ.get("CELERY_RESULT_BACKEND")

@celery.task(name="create_ad_task")
def create_ad_task(prompt, tagline, ad_format, logo_path, product_images_paths, prod_img_given, output_path):
    """The main background task to run the entire AI pipeline."""

        # --- START OF NEW DIAGNOSTIC CODE ---
    print("--- CELERY WORKER ENVIRONMENT DIAGNOSTICS ---")
    print(f"Python Executable Being Used: {sys.executable}")
    print(f"Google AI Library Version: {genai.__version__}")
    print(f"Google AI Library Location: {genai.__file__}")
    print("Full sys.path (where Python looks for modules):")
    for p in sys.path:
        print(f"  - {p}")
    print("--- END OF DIAGNOSTICS ---")

    try:
        
        dimensions = {"width": 1080, "height": 1920} # Default to 9:16
        if "1:1" in ad_format:
            dimensions = {"width": 1024, "height": 1024}
        elif "4:5" in ad_format:
            dimensions = {"width": 1080, "height": 1350}

        output_filepaths = pipeline.generate_instagram_ad(logo_path, product_images_paths, prompt, tagline, dimensions, prod_img_given, output_path)
        output_filenames = [os.path.basename(p) for p in output_filepaths]

        user_id = os.path.basename(output_path)

        return {"status": "Complete", "filenames": output_filenames, "user_id": user_id}

    except Exception as e:
        print(f"Task failed: {e}")
        raise e

