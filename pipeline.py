import os
from dotenv import load_dotenv
import google.generativeai as genai
from PIL import Image

load_dotenv()

def generate_instagram_ad(
    logo_img_path: str,
    product_images_path: list[str],
    user_prompt: str,
    tagline: str,
    dimensions: dict[str, int],
    prod_img_given: bool,
    output_path: str
) -> list[str]:
    try:
        genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
        model = genai.GenerativeModel("gemini-2.5-flash-image-preview")

        # --- CHANGE 1: Stronger prompt engineering ---
        system_prompt = f"""
        You are a creative manager at an instagram ad making agency.
        Your task is to generate three seperate images for an Instagram ad as output.
        Input - user prompt, a logo image, and maybe product images.
        Please adhere to these dimensions: height:{dimensions['height']}, width:{dimensions['width']}.

        Follow this structure for the three seperate images you need to generate:
        - First image: An introduction to the company/service. It must feature the logo prominently and generate a relevant background around it, with a short, catchy phrase, do not include the product images in this photo and do not show the user, just the logo and background around it.
        - Second image: A showcase of the product/products. If product images are provided, showcase the product/products by making a relevant background and add text in the image related to it.
        - Third image: Showcase the product being used by a happy user and use tagline in this image if given in user prompt or generate your own

        You can resize the input images if necessary.

        IMPORTANT: You must generate seperate images not merge all images into one.
        """

        prompt_text = user_prompt
        if tagline:
            prompt_text += f" This is our tagline: {tagline} use it as text for the third slide, and some other text if tagline is very short."

        contents = [
            system_prompt + "\n--- USER PROMPT ---\n" + prompt_text,
            Image.open(logo_img_path)
        ]
        if prod_img_given and product_images_path:
            for path in product_images_path:
                contents.append(Image.open(path))

        print("Generating all ad images with Gemini... This may take a moment.")
        response = model.generate_content(contents)

        filename = "gemini_response.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(str(response))


        saved_image_paths = []
        image_count = 0
        
        for part in response.parts:
            if hasattr(part, "inline_data") and part.inline_data is not None:
                image_data_bytes = part.inline_data.data
                if image_data_bytes and len(image_data_bytes) > 0:  # Check for non-empty data
                    image_count += 1
                    ext = ".png"
                    file_path = os.path.join(output_path, f"ad_image_{image_count}{ext}")
                    with open(file_path, 'wb') as f:
                        f.write(image_data_bytes)
                    saved_image_paths.append(file_path)
                    print(f"Saved generated image to: {file_path}")


        if not saved_image_paths:
            print("Warning: The model did not return any images.")
            if response.candidates:
                print(f"Candidate finish reason: {response.candidates[0].finish_reason}")
                print(f"Safety ratings: {response.candidates[0].safety_ratings}")
            else:
                print("Could not retrieve finish reason from the response.")
            return []

        # --- CHANGE 2: Code-level safeguard ---
        # If the model generated more than 3 images, only return the first 3.
        # This makes our function's output predictable.
        if len(saved_image_paths) < 3:
            print(f"Warning: Model generated {len(saved_image_paths)} images. ")
            # Here you might want to delete the extra files if needed, for now we just slice the list
            # for path_to_delete in saved_image_paths[3:]:
            #     os.remove(path_to_delete)
            return saved_image_paths

        return saved_image_paths

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return []