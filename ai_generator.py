from diffusers import StableDiffusionImg2ImgPipeline
import torch
from PIL import Image
import os

# =========================
# 🔥 CONFIG (CPU MODE)
# =========================
device = "cpu"

pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
    "runwayml/stable-diffusion-v1-5",
    torch_dtype=torch.float32,
    low_cpu_mem_usage=True
)

pipe = pipe.to(device)


# =========================
# 🤖 MULTIPLE IMAGE GENERATOR
# =========================
def generate_multiple_images(input_path, prompt, num_images=3):
    try:
        print("⏳ Generating multiple AI images...")

        # Load and resize input image
        init_image = Image.open(input_path).convert("RGB").resize((512, 512))

        # Create output folder if not exists
        output_folder = os.path.join("static", "ai_generated")
        os.makedirs(output_folder, exist_ok=True)

        generated_images = []

        # 🔥 Create slight prompt variations
        variations = [
            prompt + " modern design",
            prompt + " luxury style",
            prompt + " minimal elegant"
        ]

        for i in range(num_images):
            print(f"⚡ Generating image {i+1}...")

            result = pipe(
                prompt=variations[i % len(variations)],
                image=init_image,
                strength=0.6,              # lower = more stable
                guidance_scale=7,
                num_inference_steps=20     # lower = faster (CPU)
            )

            output_image = result.images[0]

            # Clean filename
            safe_prompt = prompt.replace(" ", "_").replace(",", "")
            filename = f"ai_generated/ai_{safe_prompt}_{i}.jpg"

            full_path = os.path.join("static", filename)

            output_image.save(full_path)

            generated_images.append(filename)

            print("✅ Saved:", filename)

        return generated_images

    except Exception as e:
        print("❌ ERROR:", e)
        return []