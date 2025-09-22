import scrapy
from urllib.parse import urljoin
import re

class RestaurantSpider(scrapy.Spider):
    name = 'restaurants'
    allowed_domains = ['tripadvisor.com']
    
    custom_settings = {
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'DOWNLOAD_DELAY': 2,
        'CONCURRENT_REQUESTS': 1,
    }
    
    def __init__(self, city_url=None, *args, **kwargs):
        super(RestaurantSpider, self).__init__(*args, **kwargs)
        if city_url:
            self.start_urls = [city_url]
        else:
            # URL de ejemplo - Restaurantes en Madrid
            self.start_urls = [
                'https://www.tripadvisor.com/Restaurants-g187514-Madrid.html'
            ]
    
    def parse(self, response):
        """Parser para la lista de restaurantes"""
        
        # Extraer restaurantes
        restaurants = response.css('div[data-automation="restaurant-card"]')
        
        for restaurant in restaurants:
            restaurant_url = restaurant.css('a::attr(href)').get()
            if restaurant_url:
                yield response.follow(restaurant_url, self.parse_restaurant)
        
        # Siguiente página
        next_page = response.css('a[aria-label="Next page"]::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)
    
    def parse_restaurant(self, response):
        """Parser para restaurante individual"""
        
        yield {
            'name': response.css('h1[data-automation="restaurant-name"]::text').get(),
            'rating': response.css('span.ZDEqb::text').get(),
            'cuisine_type': response.css('span.DsyBj.DxyfE::text').getall(),
            'price_range': response.css('span.dlMOJ::text').get(),
            'address': response.css('span.DjMRY::text').get(),
            'phone': response.css('a[href^="tel:"]::text').get(),
            'opening_hours': self.extract_hours(response),
            'features': response.css('div.SrqKb::text').getall(),
            'url': response.url
        }
    
    def extract_hours(self, response):
        """Extraer horarios de apertura"""
        hours = {}
        hour_elements = response.css('div.vQlTa.H3')
        for element in hour_elements:
            day = element.css('span.AYHFM::text').get()
            time = element.css('div.Iqt3.H3::text').get()
            if day and time:
                hours[day] = time
        return hours