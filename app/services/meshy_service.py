import os
import time
import base64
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
    Meshy accepts base64 data URIs when a public URL isn't available.

    Args:
        image_path: absolute or relative path to the image file

    Returns:
        base64 data URI string e.g. "data:image/png;base64,..."
    """
    with open(image_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")
    return f"data:image/png;base64,{encoded}"


def create_image_to_3d_task(image_path):
    """
    Submits a new Image to 3D task to Meshy.
    Returns the task ID immediately — does not wait for completion.

    Args:
        image_path: local path to the image file to convert

    Returns:
        str: task ID from Meshy

    Raises:
        Exception: if the API request fails
    """
    image_data_uri = image_to_base64(image_path)

    response = requests.post(
        f"{MESHY_API_BASE}/image-to-3d",
        headers=HEADERS,
        json={"image_url": image_data_uri}
    )

    if not response.ok:
        raise Exception(f"Meshy task creation failed: {response.status_code} {response.text}")

    return response.json()["result"]


def poll_task(task_id, interval=5, timeout=300):
    """
    Polls a Meshy task until it succeeds or fails.
    Checks every `interval` seconds, gives up after `timeout` seconds.

    Args:
        task_id: Meshy task ID to poll
        interval: seconds between each poll (default 5)
        timeout: max seconds to wait before giving up (default 300 = 5 minutes)

    Returns:
        dict: the completed task object from Meshy

    Raises:
        Exception: if task fails or times out
    """
    elapsed = 0

    while elapsed < timeout:
        response = requests.get(
            f"{MESHY_API_BASE}/image-to-3d/{task_id}",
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

        # Still processing — wait and try again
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


def generate_sculpture(image_path):
    """
    Full pipeline: converts a local image to a 3D sculpture.
    Submits task to Meshy, polls until complete, downloads
    GLB and STL files locally, and returns their paths.

    This is the main function called by the sculpture route.

    Args:
        image_path: local path to the source image file

    Returns:
        dict: {
            "sculpture_url": local path to the GLB file,
            "stl_url": local path to the STL file
        }

    Raises:
        Exception: if any step of the pipeline fails
    """
    # Step 1: submit task
    task_id = create_image_to_3d_task(image_path)

    # Step 2: poll until done
    task = poll_task(task_id)

    # Step 3: build local save paths
    base_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.normpath(os.path.join(base_dir, '..', '..'))
    uploads_dir = os.path.join(project_root, 'static', 'uploads')

    glb_path = os.path.join(uploads_dir, f"{task_id}.glb")
    stl_path = os.path.join(uploads_dir, f"{task_id}.stl")

    # Step 4: download files
    model_urls = task.get("model_urls", {})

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
