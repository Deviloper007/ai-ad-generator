# AI Instagram Ad Generator

This is a Flask and Celery application that uses Google's Gemini model to generate a three-image Instagram ad carousel based on user prompts, a logo, and optional product images.

## Features

-   Generates a 3-slide ad (Intro, Product Showcase, Call to Action).
-   Handles optional product image uploads.
-   Uses Celery for asynchronous background task processing.
-   Fully containerized with Docker and Docker Compose.

## Setup and Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd <your-repo-name>
    ```

2.  **Create an environment file:**
    Create a `.env` file and add your Google API key:
    ```env
    GOOGLE_API_KEY="your_actual_google_api_key"
    ```

3.  **Build and run with Docker Compose:**
    ```bash
    docker-compose up --build
    ```

4.  Open your browser and navigate to `http://localhost:5000`.