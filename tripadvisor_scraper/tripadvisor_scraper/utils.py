import re
from datetime import datetime
from urllib.parse import urlparse, parse_qs

class TripAdvisorUtils:
    """Utilidades para trabajar con datos de TripAdvisor"""
    
    @staticmethod
    def extract_id_from_url(url):
        """Extraer ID del lugar desde la URL"""
        match = re.search(r'-d(\d+)-', url)
        return match.group(1) if match else None
    
    @staticmethod
    def parse_date(date_string):
        """Parsear fechas de TripAdvisor"""
        if not date_string:
            return None
        
        # Intentar varios formatos
        formats = [
            '%B %Y',  # "January 2024"
            '%b %Y',  # "Jan 2024"
            '%d %B %Y',  # "15 January 2024"
            '%d de %B de %Y',  # Español
        ]
        
        for fmt in formats:
            try:
                return datetime.strptime(date_string, fmt).isoformat()
            except ValueError:
                continue
        
        return date_string  # Devolver original si no se puede parsear
    
    @staticmethod
    def clean_price(price_string):
        """Limpiar y extraer precio numérico"""
        if not price_string:
            return None
        
        # Extraer números
        numbers = re.findall(r'[\d,]+', price_string)
        if numbers:
            # Tomar el primer número y convertir
            price = numbers[0].replace(',', '')
            try:
                return float(price)
            except ValueError:
                return None
        
        return None
    
    @staticmethod
    def extract_coordinates(map_url):
        """Extraer coordenadas desde URL de mapa"""
        if not map_url:
            return None
        
        # Buscar patrón de coordenadas
        match = re.search(r'@(-?\d+\.\d+),(-?\d+\.\d+)', map_url)
        if match:
            return {
                'latitude': float(match.group(1)),
                'longitude': float(match.group(2))
            }
        
        return None
    
    @staticmethod
    def categorize_amenities(amenities_list):
        """Categorizar amenidades por tipo"""
        categories = {
            'room': ['Wi-Fi', 'Air conditioning', 'TV', 'Minibar', 'Safe'],
            'hotel': ['Pool', 'Gym', 'Spa', 'Restaurant', 'Bar', 'Parking'],
            'services': ['Room service', 'Laundry', 'Concierge', 'Airport shuttle'],
            'accessibility': ['Wheelchair', 'Elevator', 'Accessible'],
            'policies': ['Pet', 'Smoking', 'Check-in', 'Check-out']
        }
        
        categorized = {cat: [] for cat in categories}
        categorized['other'] = []
        
        for amenity in amenities_list:
            categorized_flag = False
            for category, keywords in categories.items():
                if any(keyword.lower() in amenity.lower() for keyword in keywords):
                    categorized[category].append(amenity)
                    categorized_flag = True
                    break
            
            if not categorized_flag:
                categorized['other'].append(amenity)
        
        # Eliminar categorías vacías
        return {k: v for k, v in categorized.items() if v}