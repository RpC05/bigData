# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
import json
import re
from datetime import datetime
import os

class DataCleanerPipeline:
    """Pipeline para limpiar y normalizar datos"""
    
    def process_item(self, item, spider):
        # Limpiar espacios en blanco
        for field in item:
            if isinstance(item[field], str):
                item[field] = item[field].strip()
            elif isinstance(item[field], list):
                item[field] = [i.strip() for i in item[field] if i]
        
        # Agregar timestamp
        item['scraped_date'] = datetime.now().isoformat()
        
        # Normalizar rating
        if 'rating' in item and item['rating']:
            try:
                item['rating'] = float(item['rating'].replace(',', '.'))
            except:
                pass
        
        return item

class JsonWriterPipeline:
    """Pipeline para guardar datos en JSON"""
    
    def open_spider(self, spider):
        # Crear directorio según el tipo de spider
        if spider.name == 'tripadvisor':
            output_dir = 'output/hotels'
        elif spider.name == 'restaurants':
            output_dir = 'output/restaurants'
        else:
            output_dir = 'output/reviews'
            
        os.makedirs(output_dir, exist_ok=True)
        
        # Nombre con timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'{output_dir}/{spider.name}_{timestamp}.json'
        
        self.file = open(filename, 'w', encoding='utf-8')
        self.file.write('[\n')
        self.first_item = True
        spider.logger.info(f"Guardando datos en: {filename}")
    
    def close_spider(self, spider):
        self.file.write('\n]')
        self.file.close()
    
    def process_item(self, item, spider):
        if self.first_item:
            self.first_item = False
        else:
            self.file.write(',\n')
        
        line = json.dumps(dict(item), indent=2, ensure_ascii=False)
        self.file.write(line)
        return item
