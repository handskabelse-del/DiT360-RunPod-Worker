# inference.py (Modified for CLI execution)
import argparse
from src.pipeline import DiT360Pipeline
import torch
import os
import json # New Import

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", type=str, required=True, help="The generation prompt.")
    parser.add_argument("--seed", type=int, default=0, help="The generation seed.")
    parser.add_argument("--output_path", type=str, default="result.png", help="Path to save the output image.")
    args = parser.parse_args()

    device = torch.device("cuda:0")
    pipe = DiT360Pipeline.from_pretrained("black-forest-labs/FLUX.1-dev", torch_dtype=torch.float16).to(device)
    pipe.load_lora_weights("fenghora/DiT360-Panorama-Image-Generation")

    # Use arguments for generation
    image = pipe(
        args.prompt,
        width=2048,
        height=1024,
        num_inference_steps=28,
        guidance_scale=2.8,
        generator=torch.Generator(device=device).manual_seed(args.seed),
    ).images[0]
    
    # Save the result
    image.save(args.output_path)
    
    # Create a simple JSON status file for the client to confirm success
    with open("status.json", "w") as f:
        json.dump({"status": "success", "file": args.output_path}, f)

if __name__ == "__main__":
    main()