import sys
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
from tripadvisor_scraper.spiders.tripadvisor_spider import TripAdvisorSpider
from tripadvisor_scraper.spiders.restaurants_spider import RestaurantSpider

def run_hotel_scraper(url=None):
    """Ejecutar el scraper de hoteles"""
    process = CrawlerProcess(get_project_settings())
    process.crawl(TripAdvisorSpider, url=url)
    process.start()

def run_restaurant_scraper(url=None):
    """Ejecutar el scraper de restaurantes"""
    process = CrawlerProcess(get_project_settings())
    process.crawl(RestaurantSpider, city_url=url)
    process.start()

if __name__ == "__main__":
    if len(sys.argv) > 1:
        scraper_type = sys.argv[1]
        url = sys.argv[2] if len(sys.argv) > 2 else None
        
        if scraper_type == "hotels":
            run_hotel_scraper(url)
        elif scraper_type == "restaurants":
            run_restaurant_scraper(url)
        else:
            print("Uso: python run_scraper.py [hotels|restaurants] [url]")
    else:
        print("Ejecutando scraper de hoteles por defecto...")
        run_hotel_scraper()