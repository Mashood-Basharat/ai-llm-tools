from diffusers import AutoPipelineForText2Image
import torch                                    
from datetime import datetime
import os

# Load model to CPU (quantized / 1.5 version)
model_id = "sd-legacy/stable-diffusion-v1-5"
pipe = AutoPipelineForText2Image.from_pretrained(model_id)
pipe = pipe.to("cpu")

def generate_image(prompt, num_inference_steps=10, guidance_scale=8.0):
    # Settings
    height = 416
    width = 416
   
    # Generate image
    image = pipe(
        prompt=prompt,
        height=height,
        width=width,
        num_inference_steps=num_inference_steps,
        guidance_scale=guidance_scale
    ).images[0]
   
    # Create output folder if it doesn't exist
    output_folder = "output"
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
   
    # Generate unique filename with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"image_{timestamp}.png"
    filepath = os.path.join(output_folder, filename)
   
    # Save image
    image.save(filepath)
    print(f"Image saved as {filepath}")
   
    return filename

# Original functionality - can still run standalone
if __name__ == "__main__":
    prompt = "generate an image of camel wearing glasses and standing in desert, look realistic"
    num_inference_steps = 10
    guidance_scale = 8.0
   
    filename = generate_image(prompt, num_inference_steps, guidance_scale)
    print(f"Generated: {filename}")
