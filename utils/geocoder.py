"""Free geocoding using Nominatim (OpenStreetMap)"""
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
from typing import Dict, Optional, Tuple
import logging
import time

logger = logging.getLogger(__name__)


class FreeGeocoder:
    """Free geocoding service using Nominatim/OpenStreetMap"""

    def __init__(self, user_agent: str = "LocalSearchIntelligenceAgent/1.0"):
        self.geolocator = Nominatim(user_agent=user_agent)
        self.cache = {}

    def geocode_location(self,
                        neighborhood: Optional[str] = None,
                        city: Optional[str] = None,
                        state: Optional[str] = None,
                        zip_code: Optional[str] = None,
                        country: str = "US") -> Optional[Dict]:
        """
        Geocode a location and return coordinates + details

        Returns:
            Dict with: lat, lon, display_name, bounding_box, etc.
        """
        # Build query string
        parts = []
        if neighborhood:
            parts.append(neighborhood)
        if city:
            parts.append(city)
        if state:
            parts.append(state)
        if zip_code:
            parts.append(zip_code)
        if country:
            parts.append(country)

        query = ", ".join(parts)

        # Check cache
        if query in self.cache:
            logger.debug(f"Geocode cache hit for: {query}")
            return self.cache[query]

        try:
            logger.info(f"Geocoding: {query}")
            time.sleep(1)  # Respect Nominatim usage policy (max 1 request/sec)

            location = self.geolocator.geocode(query, exactly_one=True, addressdetails=True)

            if location:
                result = {
                    'lat': location.latitude,
                    'lon': location.longitude,
                    'display_name': location.address,
                    'raw': location.raw,
                    'bounding_box': location.raw.get('boundingbox', []),
                    'address': location.raw.get('address', {}),
                    'query': query
                }

                self.cache[query] = result
                logger.info(f"Geocoded successfully: {result['display_name']}")
                return result
            else:
                logger.warning(f"No results found for: {query}")
                return None

        except (GeocoderTimedOut, GeocoderServiceError) as e:
            logger.error(f"Geocoding error for '{query}': {e}")
            return None

    def get_coordinates(self, **kwargs) -> Optional[Tuple[float, float]]:
        """Get just the coordinates (lat, lon) for a location"""
        result = self.geocode_location(**kwargs)
        if result:
            return (result['lat'], result['lon'])
        return None

    def get_bounding_box(self, **kwargs) -> Optional[Tuple[float, float, float, float]]:
        """
        Get bounding box for a location
        Returns: (min_lat, max_lat, min_lon, max_lon)
        """
        result = self.geocode_location(**kwargs)
        if result and 'bounding_box' in result:
            bbox = result['bounding_box']
            if len(bbox) == 4:
                # Nominatim returns: [min_lat, max_lat, min_lon, max_lon]
                return tuple(float(x) for x in bbox)
        return None

    def reverse_geocode(self, lat: float, lon: float) -> Optional[Dict]:
        """Reverse geocode coordinates to address"""
        cache_key = f"{lat},{lon}"

        if cache_key in self.cache:
            logger.debug(f"Reverse geocode cache hit for: {cache_key}")
            return self.cache[cache_key]

        try:
            logger.info(f"Reverse geocoding: {lat}, {lon}")
            time.sleep(1)  # Respect usage policy

            location = self.geolocator.reverse((lat, lon), exactly_one=True)

            if location:
                result = {
                    'address': location.address,
                    'raw': location.raw,
                    'address_parts': location.raw.get('address', {})
                }

                self.cache[cache_key] = result
                return result
            else:
                return None

        except (GeocoderTimedOut, GeocoderServiceError) as e:
            logger.error(f"Reverse geocoding error for {lat},{lon}: {e}")
            return None

    def get_neighborhood_info(self, **kwargs) -> Dict[str, str]:
        """Extract neighborhood/area information from geocoded result"""
        result = self.geocode_location(**kwargs)

        if not result:
            return {}

        address = result.get('address', {})

        return {
            'neighborhood': address.get('neighbourhood') or address.get('suburb', ''),
            'city': address.get('city') or address.get('town') or address.get('village', ''),
            'county': address.get('county', ''),
            'state': address.get('state', ''),
            'postcode': address.get('postcode', ''),
            'country': address.get('country', ''),
            'country_code': address.get('country_code', '').upper()
        }
