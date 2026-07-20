import io
import os
import json
import uuid
from datetime import datetime
from typing import Dict, Optional, Tuple

import cv2
import numpy as np
from PIL import Image, ImageOps, ImageFilter

from config import GENERATED_DIR, UPLOAD_DIR, HISTORY_FILE, GALLERY_FILE


class ImageProcessor:
    def __init__(self) -> None:
        self.upload_dir = UPLOAD_DIR
        self.generated_dir = GENERATED_DIR

    def load_image(self, uploaded_file) -> Image.Image:
        if uploaded_file is None:
            raise ValueError("Please upload an image first")
        image = Image.open(uploaded_file).convert("RGB")
        return image

    def save_uploaded(self, uploaded_file, filename: Optional[str] = None) -> str:
        if filename is None:
            filename = f"{uuid.uuid4().hex}.png"
        path = os.path.join(self.upload_dir, filename)
        image = self.load_image(uploaded_file)
        image.save(path)
        return path

    def preprocess_for_generation(self, image: Image.Image, target_size: Tuple[int, int] = (1024, 1024)) -> np.ndarray:
        image = image.resize(target_size, Image.LANCZOS)
        image = ImageOps.exif_transpose(image)
        arr = np.array(image)
        if arr.ndim == 2:
            arr = np.repeat(arr[:, :, None], 3, axis=2)
        return arr.astype(np.uint8)

    def create_mask(self, image: Image.Image, mask_points: Optional[list] = None) -> np.ndarray:
        width, height = image.size
        mask = np.zeros((height, width), dtype=np.uint8)
        if mask_points:
            pts = np.array(mask_points, dtype=np.int32)
            if len(pts) >= 3:
                cv2.fillPoly(mask, [pts], 255)
            else:
                cv2.circle(mask, tuple(pts[0]), 20, 255, -1)
        return mask

    def apply_mask_effect(self, image: Image.Image, mask: np.ndarray, strength: float = 0.65) -> Image.Image:
        img_array = np.array(image)
        mask_3d = np.repeat(mask[:, :, None], 3, axis=2) / 255.0
        blended = img_array.astype(np.float32) * (1 - mask_3d) + img_array.astype(np.float32) * mask_3d * 0.75
        blended = np.clip(blended, 0, 255).astype(np.uint8)
        return Image.fromarray(blended)

    def save_generated(self, image: Image.Image, prefix: str = "generated") -> str:
        filename = f"{prefix}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}.png"
        path = os.path.join(self.generated_dir, filename)
        image.save(path)
        return path

    def save_history(self, entry: Dict) -> None:
        history = self.load_json(HISTORY_FILE)
        history.append(entry)
        self.write_json(HISTORY_FILE, history)

    def save_gallery(self, entry: Dict) -> None:
        gallery = self.load_json(GALLERY_FILE)
        gallery.append(entry)
        self.write_json(GALLERY_FILE, gallery)

    def load_history(self) -> list:
        return self.load_json(HISTORY_FILE)

    def load_gallery(self) -> list:
        return self.load_json(GALLERY_FILE)

    def delete_gallery_item(self, index: int) -> None:
        gallery = self.load_json(GALLERY_FILE)
        if 0 <= index < len(gallery):
            removed = gallery.pop(index)
            os.remove(removed["path"]) if os.path.exists(removed["path"]) else None
            self.write_json(GALLERY_FILE, gallery)

    def load_json(self, path: str) -> list:
        if not os.path.exists(path):
            return []
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)

    def write_json(self, path: str, data: list) -> None:
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
