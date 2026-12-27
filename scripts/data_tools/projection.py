"""Lambert azimuthal equal-area projection around a freely chosen centre.

Every country gets its own centre, so it is never cut by the date line and its
shape is not stretched near the poles. Distances are in kilometres, y points down.
"""

import numpy as np
import shapely
from shapely.geometry.base import BaseGeometry

EARTH_RADIUS_KM = 6371.0


class LocalProjection:
    def __init__(self, longitude: float, latitude: float) -> None:
        self._lon = np.radians(longitude)
        self._lat = np.radians(latitude)

    def project(self, geometry: BaseGeometry) -> BaseGeometry:
        return shapely.transform(geometry, self._forward)

    def _forward(self, degrees: np.ndarray) -> np.ndarray:
        lon = np.radians(degrees[:, 0]) - self._lon
        lat = np.radians(degrees[:, 1])
        sin0, cos0 = np.sin(self._lat), np.cos(self._lat)
        cos_distance = sin0 * np.sin(lat) + cos0 * np.cos(lat) * np.cos(lon)
        # the opposite point of the Earth would be infinitely far
        scale = EARTH_RADIUS_KM * np.sqrt(2 / np.maximum(1 + cos_distance, 1e-9))
        x = scale * np.cos(lat) * np.sin(lon)
        y = scale * (cos0 * np.sin(lat) - sin0 * np.cos(lat) * np.cos(lon))
        return np.column_stack((x, -y))

    def unproject(self, points: np.ndarray) -> np.ndarray:
        return np.array([self.to_degrees(x, y) for x, y in points])

    def to_degrees(self, x: float, y: float) -> tuple[float, float]:
        rho = float(np.hypot(x, y))
        if rho == 0:
            return float(np.degrees(self._lon)), float(np.degrees(self._lat))
        angle = 2 * np.arcsin(rho / (2 * EARTH_RADIUS_KM))
        sin0, cos0 = np.sin(self._lat), np.cos(self._lat)
        lat = np.arcsin(np.cos(angle) * sin0 - y * np.sin(angle) * cos0 / rho)
        lon = self._lon + np.arctan2(
            x * np.sin(angle), rho * cos0 * np.cos(angle) + y * sin0 * np.sin(angle))
        return float(np.degrees(lon)), float(np.degrees(lat))


def distance_km(lon1, lat1, lon2, lat2) -> np.ndarray:
    """Great-circle distance, works with numbers and arrays."""
    lon1, lat1, lon2, lat2 = map(np.radians, (lon1, lat1, lon2, lat2))
    value = (np.sin((lat2 - lat1) / 2) ** 2
             + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2)
    return 2 * EARTH_RADIUS_KM * np.arcsin(np.sqrt(np.clip(value, 0, 1)))
