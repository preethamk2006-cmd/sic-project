from typing import List, Dict


class StyleDatabase:
    def __init__(self) -> None:
        self.styles = [
            "Modern",
            "Minimal",
            "Luxury",
            "Scandinavian",
            "Japandi",
            "Industrial",
            "Traditional",
            "Bohemian",
            "Rustic",
            "Contemporary",
            "Classic",
            "Coastal",
            "Farmhouse",
            "Mediterranean",
            "Luxury Hotel",
            "Dark Theme",
            "White Theme",
            "Black Theme",
            "Wood Theme",
            "Vintage",
            "Futuristic",
        ]
        self.colors = [
            "White",
            "Black",
            "Grey",
            "Beige",
            "Cream",
            "Blue",
            "Green",
            "Brown",
            "Golden",
            "Monochrome",
            "Pastel",
        ]
        self.furniture = [
            "Sofa",
            "TV Unit",
            "Dining Table",
            "Curtains",
            "Carpet",
            "Wall Art",
            "Plants",
            "Bookshelf",
            "Lighting",
            "Study Table",
            "Wardrobe",
            "Bed",
            "Office Desk",
            "Kitchen Cabinets",
        ]

    def get_styles(self) -> List[str]:
        return self.styles

    def get_colors(self) -> List[str]:
        return self.colors

    def get_furniture(self) -> List[str]:
        return self.furniture

    def get_theme_recommendations(self, style: str) -> Dict[str, str]:
        mapping = {
            "Modern": "Warm neutrals with walnut accents",
            "Luxury": "Champagne gold and marble",
            "Scandinavian": "Soft white and light oak",
            "Japandi": "Sage green and muted beige",
            "Industrial": "Charcoal and blackened metal",
            "Traditional": "Deep navy and cream",
            "Bohemian": "Terracotta and earthy green",
        }
        return mapping.get(style, "Neutral tones with subtle contrast")
