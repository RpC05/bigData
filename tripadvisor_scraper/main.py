#!/usr/bin/env python3
import argparse
import sys
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
from tripadvisor_scraper.spiders.tripadvisor_spider import TripAdvisorSpider
from tripadvisor_scraper.spiders.restaurants_spider import RestaurantSpider
from tripadvisor_scraper.spiders.reviews_spider import ReviewsSpider
from tripadvisor_scraper.exporters import DataExporter
import json
import os

class TripAdvisorScraperTool:
    """Herramienta principal para scraping de TripAdvisor"""
    
    def __init__(self):
        self.settings = get_project_settings()
        self.data = []
    
    def scrape_hotels(self, url, output_format='json'):
        """Scraping de hoteles"""
        print(f"🏨 Iniciando scraping de hoteles desde: {url}")
        
        output_file = 'hotels_temp.json'
        self.settings['FEEDS'] = {
            output_file: {'format': 'json'}
        }
        
        process = CrawlerProcess(self.settings)
        process.crawl(TripAdvisorSpider, url=url)
        process.start()
        
        # Leer datos y exportar
        self._export_data(output_file, 'hotels', output_format)
    
    def scrape_restaurants(self, url, output_format='json'):
        """Scraping de restaurantes"""
        print(f"🍽️  Iniciando scraping de restaurantes desde: {url}")
        
        output_file = 'restaurants_temp.json'
        self.settings['FEEDS'] = {
            output_file: {'format': 'json'}
        }
        
        process = CrawlerProcess(self.settings)
        process.crawl(RestaurantSpider, city_url=url)
        process.start()
        
        self._export_data(output_file, 'restaurants', output_format)
    
    def scrape_reviews(self, url, max_reviews=50, output_format='json'):
        """Scraping de reviews"""
        print(f"💬 Iniciando scraping de reviews desde: {url}")
        print(f"   Máximo de reviews a extraer: {max_reviews}")
        
        output_file = 'reviews_temp.json'
        self.settings['FEEDS'] = {
            output_file: {'format': 'json'}
        }
        
        process = CrawlerProcess(self.settings)
        process.crawl(ReviewsSpider, place_url=url, max_reviews=max_reviews)
        process.start()
        
        self._export_data(output_file, 'reviews', output_format)
    
    def _export_data(self, temp_file, data_type, output_format):
        """Exportar datos al formato deseado"""
        if os.path.exists(temp_file):
            with open(temp_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if data:
                exporter = DataExporter(data, f'output/{data_type}/{data_type}')
                
                if output_format == 'csv':
                    exporter.to_csv()
                elif output_format == 'excel':
                    exporter.to_excel()
                else:
                    exporter.to_json_formatted()
            
            # Limpiar archivo temporal
            os.remove(temp_file)
            print(f"✅ Scraping completado. Se extrajeron {len(data)} elementos.")
        else:
            print("❌ No se pudieron extraer datos.")

def main():
    """Función principal con interfaz de línea de comandos"""
    parser = argparse.ArgumentParser(
        description='🕷️ TripAdvisor Scraper - Herramienta de Web Scraping',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
            Ejemplos de uso:
  
            Hoteles:
                python main.py hotels "https://www.tripadvisor.com/Hotels-g187497-Barcelona_Catalonia-Hotels.html"
  
            Restaurantes:
                python main.py restaurants "https://www.tripadvisor.com/Restaurants-g187514-Madrid.html" --format excel
  
            Reviews:
                python main.py reviews "https://www.tripadvisor.com/Hotel_Review-g187497-d190895-Reviews-Hotel_Casa_Fuster-Barcelona_Catalonia.html" --max-reviews 100
        """
    )
    
    parser.add_argument(
        'type',
        choices=['hotels', 'restaurants', 'reviews'],
        help='Tipo de datos a extraer'
    )
    
    parser.add_argument(
        'url',
        help='URL de TripAdvisor para scraping'
    )
    
    parser.add_argument(
        '--format',
        choices=['json', 'csv', 'excel'],
        default='json',
        help='Formato de salida (default: json)'
    )
    
    parser.add_argument(
        '--max-reviews',
        type=int,
        default=50,
        help='Número máximo de reviews a extraer (default: 50)'
    )
    
    args = parser.parse_args()
    
    # Validar URL
    if not args.url.startswith('https://www.tripadvisor.com'):
        print("❌ Error: La URL debe ser de TripAdvisor")
        sys.exit(1)
    
    # Crear instancia del scraper
    scraper = TripAdvisorScraperTool()
    
    try:
        if args.type == 'hotels':
            scraper.scrape_hotels(args.url, args.format)
        elif args.type == 'restaurants':
            scraper.scrape_restaurants(args.url, args.format)
        elif args.type == 'reviews':
            scraper.scrape_reviews(args.url, args.max_reviews, args.format)
    except Exception as e:
        print(f"❌ Error durante el scraping: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()