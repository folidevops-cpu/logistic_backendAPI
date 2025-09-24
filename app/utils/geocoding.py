from typing import Optional, Tuple
import requests

def geocode_address(address: str) -> Optional[Tuple[float, float]]:
    """Geocode an address to get latitude and longitude"""
    
    # Using OpenStreetMap Nominatim API (free)
    url = "https://nominatim.openstreetmap.org/search"
    params = {
        'q': address,
        'format': 'json',
        'limit': 1,
        'addressdetails': 1
    }
    
    headers = {
        'User-Agent': 'LogisticsPlatform/1.0'
    }
    
    try:
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        if data:
            result = data[0]
            return float(result['lat']), float(result['lon'])
        
        return None
        
    except Exception as e:
        print(f"Error geocoding address: {e}")
        return None

def reverse_geocode(latitude: float, longitude: float) -> Optional[str]:
    """Reverse geocode coordinates to get address"""
    
    url = "https://nominatim.openstreetmap.org/reverse"
    params = {
        'lat': latitude,
        'lon': longitude,
        'format': 'json',
        'addressdetails': 1
    }
    
    headers = {
        'User-Agent': 'LogisticsPlatform/1.0'
    }
    
    try:
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        if 'display_name' in data:
            return data['display_name']
        
        return None
        
    except Exception as e:
        print(f"Error reverse geocoding: {e}")
        return None

def validate_coordinates(latitude: float, longitude: float) -> bool:
    """Validate that coordinates are within valid ranges"""
    return -90 <= latitude <= 90 and -180 <= longitude <= 180

def format_address(address_components: dict) -> str:
    """Format address components into a readable address string"""
    
    parts = []
    
    # Add house number and street
    if 'house_number' in address_components:
        parts.append(address_components['house_number'])
    if 'road' in address_components:
        parts.append(address_components['road'])
    
    # Add city/town
    city = (address_components.get('city') or 
            address_components.get('town') or 
            address_components.get('village'))
    if city:
        parts.append(city)
    
    # Add state/province
    if 'state' in address_components:
        parts.append(address_components['state'])
    
    # Add country
    if 'country' in address_components:
        parts.append(address_components['country'])
    
    return ', '.join(parts)