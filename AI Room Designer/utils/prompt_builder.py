from typing import Dict, List, Optional


class PromptBuilder:
    def __init__(self) -> None:
        self.default_negative = [
            "low quality",
            "blurry",
            "distorted",
            "extra rooms",
            "changed room layout",
            "changed camera angle",
            "deformed furniture",
            "duplicate objects",
            "watermark",
            "text",
            "logo",
            "oversaturated",
            "cartoon",
            "painting",
            "unrealistic proportions",
        ]

    def build_prompt(
        self,
        room_type: str,
        style: str,
        budget: str,
        room_size: str,
        colors: List[str],
        furniture: List[str],
        instructions: str,
        detected_room_type: Optional[str] = None,
    ) -> Dict[str, str]:
        color_text = ", ".join(colors) if colors else "white and beige"
        furniture_text = ", ".join(furniture) if furniture else "premium contemporary furniture"
        room_context = detected_room_type or room_type
        budget_descriptor = self._budget_descriptor(budget)
        size_descriptor = self._size_descriptor(room_size)
        base = (
            f"Transform the uploaded {room_context.lower()} into a {style.lower()} {room_type.lower()} while preserving the original room structure, walls, doors, windows, ceiling, floor shape, perspective, dimensions, camera angle, and proportions. "
            f"Replace or refine the furniture with {furniture_text}, update the color palette to {color_text}, enhance the lighting, curtains, decor, plants, textures, and materials, and create a {budget_descriptor} {size_descriptor} interior. "
            f"Keep realistic shadows, reflections, natural lighting, furniture scale, object placement, and room proportions. The result should look like a professionally renovated version of the same room, not a different room. "
            f"Ultra realistic, architectural interior photography, highly detailed, premium materials, realistic textures, 8K"
        )
        if instructions:
            base = f"{base}, {instructions}"
        return {
            "prompt": base,
            "negative_prompt": ", ".join(self.default_negative),
        }

    def _budget_descriptor(self, budget: str) -> str:
        mapping = {
            "Low": "budget-friendly",
            "Medium": "balanced",
            "Premium": "premium",
            "Luxury": "luxury",
        }
        return mapping.get(budget, "premium")

    def _size_descriptor(self, room_size: str) -> str:
        mapping = {
            "Small": "compact",
            "Medium": "well-proportioned",
            "Large": "spacious",
        }
        return mapping.get(room_size, "well-proportioned")
