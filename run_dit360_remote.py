# run_dit360_remote.py (Your local client script)
import requests
import json
import time

# --- CONFIGURATION ---
RUNPOD_API_KEY = "YOUR_RUNPOD_API_KEY" # ⬅️ REPLACE THIS
RUNPOD_ENDPOINT_ID = "YOUR_RUNPOD_ENDPOINT_ID" # ⬅️ REPLACE THIS
PROMPT_FILE = "prompt.txt"
SEED = 42

def send_job(prompt, seed):
    url = f"https://api.runpod.ai/v2/{RUNPOD_ENDPOINT_ID}/run"
    headers = {
        "Authorization": f"Bearer {RUNPOD_API_KEY}",
        "Content-Type": "application/json"
    }

    # The input matches the arguments of the remote inference.py script
    payload = {
        "input": {
            "prompt": prompt,
            "seed": seed,
            "output_path": "output.png" 
        }
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as err:
        print(f"HTTP error occurred: {err}")
        print(f"Response body: {response.text}")
        return None

def check_job_status(job_id):
    url = f"https://api.runpod.ai/v2/{RUNPOD_ENDPOINT_ID}/status/{job_id}"
    headers = {"Authorization": f"Bearer {RUNPOD_API_KEY}"}
    
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()

def download_output(job_id, output_filename):
    # This uses a generic RunPod /output endpoint for fetching results
    url = f"https://api.runpod.ai/v2/{RUNPOD_ENDPOINT_ID}/output/{job_id}"
    headers = {"Authorization": f"Bearer {RUNPOD_API_KEY}"}
    
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    
    result = response.json()
    
    # The output from the run is a list of file objects
    if result.get('output') and isinstance(result['output'], list):
        for item in result['output']:
            if item.get('fileName') == output_filename:
                # The 'image' field contains the base64 encoded image data
                base64_data = item['image']
                
                # Decode and save the file (requires base64 library)
                import base64
                with open(output_filename, "wb") as f:
                    f.write(base64.b64decode(base64_data))
                print(f"✅ Successfully downloaded result to {output_filename}")
                return True
                
    print("❌ Error: Output file not found in job results.")
    return False


if __name__ == "__main__":
    if not os.path.exists(PROMPT_FILE):
        print(f"ERROR: Create a file named '{PROMPT_FILE}' with your desired prompt.")
        with open(PROMPT_FILE, 'w') as f:
            f.write("A stunning 360-degree panoramic view of a cyberpunk city at sunset, highly detailed.")
        exit(1)

    with open(PROMPT_FILE, 'r') as f:
        prompt_text = f.read().strip()

    print(f"Submitting job with prompt: '{prompt_text[:50]}...'")
    
    job_response = send_job(prompt_text, SEED)
    
    if not job_response or 'id' not in job_response:
        print("❌ Failed to start job.")
        exit(1)
        
    job_id = job_response['id']
    print(f"Job submitted successfully. Job ID: {job_id}")

    # --- Polling for Result ---
    status = "IN_QUEUE"
    while status in ["IN_QUEUE", "IN_PROGRESS"]:
        time.sleep(10) # Wait 10 seconds between checks
        job_status = check_job_status(job_id)
        status = job_status.get('status')
        print(f"Current status: {status}")
        
        if status == "FAILED":
            print(f"❌ Job failed. Detail: {job_status.get('error')}")
            exit(1)

    if status == "COMPLETED":
        # The output path matches the default in the modified inference.py
        download_output(job_id, "output.png") 
    else:
        print(f"Job ended with unexpected status: {status}")