from typing import Dict, List, Sequence

class ChartCommon:
    # Central place to define/extend camera groups
    CAMERA_GROUPS: Dict[str, List[str]] = {
        "HAN_RIVER": ["DANANG_HAN_RIVER_BRIDGE"],
        "DRAGON_BRIDGE": ["DANANG_DRAGON_BRIDGE"],
        # Add more: "HOSPITAL_C": ["CAM1", "CAM2", ...]
    }

    @classmethod
    def resolve_ids(cls, intersection_or_group: str) -> List[str]:
        """Return list of intersection_ids for a given id or group key."""
        if intersection_or_group in cls.CAMERA_GROUPS:
            return cls.CAMERA_GROUPS[intersection_or_group]
        return [intersection_or_group]

    @staticmethod
    def time_period(hour: int) -> str:
        if 5 <= hour <= 9:
            return "morning"
        if 10 <= hour <= 13:
            return "midday"
        if 14 <= hour <= 16:
            return "afternoon"
        if 17 <= hour <= 20:
            return "evening"
        return "night"

    @staticmethod
    def trend(values: Sequence[float]) -> str:
        """Simple linear regression slope-based trend: increasing/decreasing/stable."""
        n = len(values)
        if n < 2:
            return "stable"
        xs = list(range(n))
        sum_x = sum(xs)
        sum_y = sum(values)
        sum_xy = sum(xs[i] * values[i] for i in range(n))
        sum_x2 = sum(x * x for x in xs)
        denom = n * sum_x2 - sum_x * sum_x
        if denom == 0:
            return "stable"
        slope = (n * sum_xy - sum_x * sum_y) / denom
        if slope > 0.1:
            return "increasing"
        if slope < -0.1:
            return "decreasing"
        return "stable"