import os
import time
import base64
import mimetypes
import requests
from app.config import Config

MESHY_API_BASE = "https://api.meshy.ai/openapi/v1"
HEADERS = {
    "Authorization": f"Bearer {Config.MESHY_API_KEY}",
    "Content-Type": "application/json"
}

def image_to_base64(image_path):
    """
    Converts a local image file to a base64 data URI.
    Used when sending local files to Meshy APIs that require
    a URL or data URI (since local files aren't publicly accessible).

    Args:
        image_path: local path to the image file

    Returns:
        str: base64 data URI e.g. "data:image/png;base64,..."
    """
    with open(image_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    mime = mimetypes.guess_type(image_path)[0] or "image/png"  # uploads can be JPG
    return f"data:{mime};base64,{encoded}"

def poll_task(endpoint, task_id, interval=5, timeout=300):
    """
    Polls a Meshy task until it succeeds or fails.
    Works for any Meshy task type (text-to-image, image-to-image, image-to-3d).

    Args:
        endpoint: the API endpoint name e.g. "text-to-image"
        task_id: Meshy task ID to poll
        interval: seconds between each poll (default 5)
        timeout: max seconds to wait (default 300 = 5 minutes)

    Returns:
        dict: the completed task object from Meshy

    Raises:
        Exception: if task fails or times out
    """
    elapsed = 0

    while elapsed < timeout:
        response = requests.get(
            f"{MESHY_API_BASE}/{endpoint}/{task_id}",
            headers=HEADERS
        )

        if not response.ok:
            raise Exception(f"Meshy poll failed: {response.status_code} {response.text}")

        task = response.json()
        status = task.get("status")

        if status == "SUCCEEDED":
            return task
        elif status == "FAILED":
            raise Exception(f"Meshy task failed: {task.get('task_error', {}).get('message', 'Unknown error')}")

        time.sleep(interval)
        elapsed += interval

    raise Exception(f"Meshy task timed out after {timeout} seconds")


def download_file(url, destination):
    """
    Downloads a file from a URL and saves it to a local path.

    Args:
        url: public URL to download from
        destination: local file path to save to
    """
    response = requests.get(url, stream=True)
    response.raise_for_status()

    with open(destination, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            f.write(chunk)


def get_uploads_dir():
    """
    Returns the absolute path to the static/uploads directory.
    Computed relative to this file's location to work on any machine.
    """
    base_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.normpath(os.path.join(base_dir, '..', '..'))
    return os.path.join(project_root, 'static', 'uploads')


def generate_image(prompt):
    """
    Generates a new image from a text prompt using Meshy's Text to Image API.
    This is used for the FIRST iteration of a generation.

    Pipeline:
        1. POST to /text-to-image with the prompt
        2. Poll until SUCCEEDED
        3. Download the resulting image locally

    Args:
        prompt: text description of the image to generate

    Returns:
        dict: {
            "image_url": local path to the downloaded image,
            "task_id": Meshy task ID (stored so it can be chained into image-to-3d)
        }
    """
    # Step 1: submit task
    response = requests.post(
        f"{MESHY_API_BASE}/text-to-image",
        headers=HEADERS,
        json={
            "ai_model": "nano-banana",
            "prompt": prompt,
            "aspect_ratio": "1:1"
        }
    )

    if not response.ok:
        raise Exception(f"Meshy text-to-image failed: {response.status_code} {response.text}")

    task_id = response.json()["result"]

    # Step 2: poll until done
    task = poll_task("text-to-image", task_id)

    # Step 3: download the image
    image_url = task["image_urls"][0]
    uploads_dir = get_uploads_dir()
    local_path = os.path.join(uploads_dir, f"{task_id}.png")
    download_file(image_url, local_path)

    return {
        "image_url": local_path,
        "task_id": task_id
    }


def refine_image(prompt, previous_image_path):
    """
    Refines an existing image using Meshy's Image to Image API.
    Used for iterations 2 and 3.

    Args:
        prompt: text description of the changes to apply
        previous_image_path: local path to the previous iteration's image
                             (converted to base64 since files are local)

    Returns:
        dict: {
            "image_url": local path to the downloaded refined image,
            "task_id": new Meshy task ID
        }
    """
    image_data_uri = image_to_base64(previous_image_path)

    response = requests.post(
        f"{MESHY_API_BASE}/image-to-image",
        headers=HEADERS,
        json={
            "ai_model": "nano-banana",
            "prompt": prompt,
            "reference_image_urls": [image_data_uri]
        }
    )

    if not response.ok:
        raise Exception(f"Meshy image-to-image failed: {response.status_code} {response.text}")

    task_id = response.json()["result"]
    task = poll_task("image-to-image", task_id)

    image_url = task["image_urls"][0]
    uploads_dir = get_uploads_dir()
    local_path = os.path.join(uploads_dir, f"{task_id}.png")
    download_file(image_url, local_path)

    return {
        "image_url": local_path,
        "task_id": task_id
    }


def generate_sculpture(image_path):
    """
    Converts a previously generated image into a 3D sculpture
    using Meshy's Image to 3D API.

    Uses input_task_id to chain directly from a completed text-to-image
    or image-to-image task — no need to re-upload the image.

    Pipeline:
        1. POST to /image-to-3d with input_task_id
        2. Poll until SUCCEEDED
        3. Download GLB and STL files locally

    Args:
        input_task_id: Meshy task ID of the chosen iteration's image
                       (must be a completed text-to-image or image-to-image task)

    Returns:
        dict: {
            "sculpture_url": local path to the GLB file,
            "stl_url": local path to the STL file
        }
    """
    # Step 1: submit task
    response = requests.post(
        f"{MESHY_API_BASE}/image-to-3d",
        headers=HEADERS,
        json={"image_url": image_to_base64(image_path)}
    )

    if not response.ok:
        raise Exception(f"Meshy image-to-3d failed: {response.status_code} {response.text}")

    task_id = response.json()["result"]

    # Step 2: poll until done
    task = poll_task("image-to-3d", task_id)

    # Step 3: download GLB and STL
    uploads_dir = get_uploads_dir()
    model_urls = task.get("model_urls", {})

    glb_path = os.path.join(uploads_dir, f"{task_id}.glb")
    stl_path = os.path.join(uploads_dir, f"{task_id}.stl")

    if model_urls.get("glb"):
        download_file(model_urls["glb"], glb_path)
    else:
        raise Exception("Meshy response missing GLB URL")

    if model_urls.get("stl"):
        download_file(model_urls["stl"], stl_path)
    else:
        raise Exception("Meshy response missing STL URL")

    return {
        "sculpture_url": glb_path,
        "stl_url": stl_path
    }
