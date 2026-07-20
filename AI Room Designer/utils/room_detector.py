from typing import List


class RoomDetector:
    def __init__(self) -> None:
        self.room_types = [
            "Living Room",
            "Bedroom",
            "Kitchen",
            "Bathroom",
            "Dining Room",
            "Office",
            "Balcony",
            "Cafe",
            "Hotel",
            "Villa",
        ]

    def detect_room_type(self, user_hint: str) -> str:
        if not user_hint:
            return "Living Room"
        normalized = user_hint.lower()
        for room in self.room_types:
            if room.lower() in normalized:
                return room
        return "Living Room"

    def get_room_types(self) -> List[str]:
        return self.room_types
