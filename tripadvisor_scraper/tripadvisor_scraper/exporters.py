import csv
import json
import pandas as pd
from datetime import datetime
import os

class DataExporter:
    """Clase para exportar datos scraped a diferentes formatos"""
    
    def __init__(self, data, filename_base):
        self.data = data
        self.filename_base = filename_base
        self.timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    def to_csv(self):
        """Exportar a CSV"""
        filename = f"{self.filename_base}_{self.timestamp}.csv"
        
        # Aplanar datos anidados
        flat_data = []
        for item in self.data:
            flat_item = self._flatten_dict(item)
            flat_data.append(flat_item)
        
        # Escribir CSV
        if flat_data:
            keys = flat_data[0].keys()
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=keys)
                writer.writeheader()
                writer.writerows(flat_data)
        
        print(f"Datos exportados a: {filename}")
        return filename
    
    def to_excel(self):
        """Exportar a Excel con múltiples hojas"""
        filename = f"{self.filename_base}_{self.timestamp}.xlsx"
        
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            # Hoja principal
            df_main = pd.DataFrame(self.data)
            df_main.to_excel(writer, sheet_name='Datos Principales', index=False)
            
            # Si hay reviews, crear hoja separada
            if any('reviews' in item for item in self.data):
                all_reviews = []
                for item in self.data:
                    if 'reviews' in item and item['reviews']:
                        for review in item['reviews']:
                            review['place_name'] = item.get('name', '')
                            all_reviews.append(review)
                
                if all_reviews:
                    df_reviews = pd.DataFrame(all_reviews)
                    df_reviews.to_excel(writer, sheet_name='Reviews', index=False)
        
        print(f"Datos exportados a: {filename}")
        return filename
    
    def to_json_formatted(self):
        """Exportar a JSON formateado"""
        filename = f"{self.filename_base}_{self.timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)
        
        print(f"Datos exportados a: {filename}")
        return filename
    
    def _flatten_dict(self, d, parent_key='', sep='_'):
        """Aplanar diccionarios anidados"""
        items = []
        for k, v in d.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            if isinstance(v, dict):
                items.extend(self._flatten_dict(v, new_key, sep=sep).items())
            elif isinstance(v, list):
                items.append((new_key, ', '.join(map(str, v))))
            else:
                items.append((new_key, v))
        return dict(items)