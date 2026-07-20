import os
from typing import Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageOps

try:
    import torch
except Exception:  # pragma: no cover
    torch = None

from config import MODEL_NAME, USE_GPU
from utils.prompt_builder import PromptBuilder


class AIGenerator:
    def __init__(self) -> None:
        self.device = self._detect_device()
        self.pipe = None
        self.prompt_builder = PromptBuilder()

    def _detect_device(self) -> str:
        if torch is None:
            return "cpu"
        if USE_GPU and torch.cuda.is_available():
            return "cuda"
        if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            return "mps"
        return "cpu"

    def is_available(self) -> bool:
        return self.device != "cpu" or (torch is not None and (torch.cuda.is_available() or (hasattr(torch.backends, "mps") and torch.backends.mps.is_available())))

    def generate(
        self,
        image: Image.Image,
        room_type: str = "",
        style: str = "",
        budget: str = "",
        room_size: str = "",
        colors: Optional[list] = None,
        furniture: Optional[list] = None,
        instructions: str = "",
        steps: int = 25,
        guidance_scale: float = 7.5,
        seed: int = 42,
        output_size: Tuple[int, int] = (1024, 1024),
        redesign_level: str = "medium",
        mask: Optional[np.ndarray] = None,
        **kwargs,
    ) -> Image.Image:
        if colors is None:
            colors = []
        if furniture is None:
            furniture = []
        image = ImageOps.exif_transpose(image).convert("RGB")
        detected_room_type = self.detect_room_type(image)
        strength = self._resolve_denoising_strength(style, budget, instructions, redesign_level)
        if self.pipe is None:
            self._load_pipeline()
        if self.pipe is None:
            return self._fallback_generation(image, style, colors, mask)

        prompt_data = self.prompt_builder.build_prompt(
            room_type,
            style,
            budget,
            room_size,
            colors,
            furniture,
            instructions,
            detected_room_type=detected_room_type,
        )
        resized_image = image.resize(output_size, Image.LANCZOS)
        generator = torch.Generator(device=self.device).manual_seed(seed) if torch is not None and self.device != "cpu" else torch.Generator().manual_seed(seed)
        result = self.pipe(
            prompt=prompt_data["prompt"],
            image=resized_image,
            negative_prompt=prompt_data["negative_prompt"],
            num_inference_steps=steps,
            guidance_scale=guidance_scale,
            strength=strength,
            generator=generator,
        ).images[0]
        return result

    def _load_pipeline(self) -> None:
        if torch is None:
            self.pipe = None
            return
        try:
            from diffusers import StableDiffusionXLImg2ImgPipeline
            self.pipe = StableDiffusionXLImg2ImgPipeline.from_pretrained(
                MODEL_NAME,
                torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                use_auth_token=os.getenv("HF_TOKEN") or None,
            )
            self.pipe.to(self.device)
        except Exception:
            self.pipe = None

    def detect_room_type(self, image: Image.Image) -> str:
        arr = np.array(image)
        gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        edge_density = float(np.mean(edges > 0))
        ratio = arr.shape[1] / max(arr.shape[0], 1)
        brightness = float(np.mean(arr))
        if ratio > 1.35 and edge_density < 0.12:
            return "Living Room"
        if ratio < 0.95 and brightness > 140:
            return "Bathroom"
        if ratio > 1.15 and edge_density > 0.16:
            return "Kitchen"
        if brightness > 155:
            return "Bedroom"
        return "Office"

    def _resolve_denoising_strength(self, style: str, budget: str, instructions: str, redesign_level: Optional[str] = None) -> float:
        text = f"{style} {budget} {instructions}".lower()
        if redesign_level is not None:
            mapping = {
                "minor": 0.35,
                "medium": 0.5,
                "complete": 0.7,
            }
            normalized = (redesign_level or "medium").lower()
            if normalized in mapping:
                return mapping[normalized]
        if any(keyword in text for keyword in ["complete makeover", "full redesign", "major renovation"]):
            return 0.70
        if any(keyword in text for keyword in ["refresh", "light update", "minor", "soft"]):
            return 0.35
        if budget in {"Premium", "Luxury"}:
            return 0.55
        if style.lower() in {"luxury", "futuristic", "modern"}:
            return 0.5
        return 0.45

    def _fallback_generation(self, image: Image.Image, style: str, colors: list, mask: Optional[np.ndarray] = None) -> Image.Image:
        width, height = image.size
        base = np.array(image).astype(np.float32)
        hsv = cv2.cvtColor(base.astype(np.uint8), cv2.COLOR_RGB2HSV)
        hue = hsv[:, :, 0].astype(np.float32)
        if any(color.lower() in {"white", "beige", "cream"} for color in colors):
            hue = np.clip(hue + 8, 0, 179)
        elif any(color.lower() in {"blue", "green"} for color in colors):
            hue = np.clip(hue + 18, 0, 179)
        elif any(color.lower() in {"brown", "golden", "wood"} for color in colors):
            hue = np.clip(hue + 5, 0, 179)
        hsv[:, :, 0] = hue
        hsv[:, :, 1] = np.clip(hsv[:, :, 1] * 0.95, 0, 255)
        hsv[:, :, 2] = np.clip(hsv[:, :, 2] * 1.04 + 4, 0, 255)
        stylized = cv2.cvtColor(hsv, cv2.COLOR_HSV2RGB).astype(np.float32)
        if "luxury" in style.lower() or "modern" in style.lower() or "futuristic" in style.lower():
            stylized = cv2.detailEnhance(stylized.astype(np.uint8), sigma_s=20, sigma_r=0.15)
        else:
            stylized = cv2.GaussianBlur(stylized.astype(np.uint8), (0, 0), 0.7)
        result = stylized.astype(np.uint8)
        if mask is not None:
            mask_image = np.zeros((height, width), dtype=np.uint8)
            mask_array = np.array(mask)
            if mask_array.ndim == 2:
                mask_image = mask_array.astype(np.uint8)
            elif mask_array.ndim == 3:
                mask_image = mask_array[:, :, 0].astype(np.uint8)
            mask_image = cv2.resize(mask_image, (width, height), interpolation=cv2.INTER_LINEAR)
            mask_image = cv2.threshold(mask_image, 127, 255, cv2.THRESH_BINARY)[1]
            mask_image = mask_image.astype(np.float32) / 255.0
            combined = np.array(image).astype(np.float32)
            combined = combined * (1 - mask_image[:, :, None]) + result.astype(np.float32) * mask_image[:, :, None]
            result = combined.astype(np.uint8)
        return Image.fromarray(result).resize((width, height), Image.LANCZOS)
