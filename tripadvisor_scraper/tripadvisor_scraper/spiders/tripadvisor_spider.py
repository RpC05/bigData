import scrapy
import re
from urllib.parse import urljoin
from scrapy_playwright.page import PageMethod

class TripAdvisorSpider(scrapy.Spider):
    name = 'tripadvisor'
    allowed_domains = ['tripadvisor.com', 'tripadvisor.com.pe', 'tripadvisor.es']
    
    custom_settings = {
        'HTTPCACHE_ENABLED': False,
        'DOWNLOAD_DELAY': 5,
        'RANDOMIZE_DOWNLOAD_DELAY': True,
        'CONCURRENT_REQUESTS': 1,
        'ROBOTSTXT_OBEY': False,
    }
    
    def __init__(self, url=None, *args, **kwargs):
        super(TripAdvisorSpider, self).__init__(*args, **kwargs)
        self.start_urls = [url] if url else ['https://www.tripadvisor.com.pe/Hotels-g294316-Lima_Lima_Region-Hotels.html']
        self.hotels_extracted = 0
        self.target_hotels = 1566

    def start_requests(self):
        for url in self.start_urls:
            # Usamos meta={'playwright': True} para decirle a Scrapy
            # que use el navegador para esta petición.
            yield scrapy.Request(
                url, 
                callback=self.parse, 
                meta={
                    'playwright': True,
                    'playwright_page_methods': [
                        PageMethod('wait_for_selector', 
                                   "//li[contains(@class, 'stFPg')]//div[@data-automation='hotel-card-title']//a",
                                   timeout=60000),
                    ],
                }
            )

    def parse(self, response):
        self.logger.info(f"📄 Procesando página: {response.url}")
        
        hotels = response.xpath("//li[contains(@class, 'stFPg') and .//div[@data-automation='hotel-card-title']]")
        self.logger.info(f"📊 Hoteles válidos encontrados en esta página: {len(hotels)}")
        
        if not hotels:
             self.logger.warning("No se encontraron hoteles. Revisa la estructura del HTML o si hay un CAPTCHA.")
        
        for hotel in hotels:
            hotel_data = {
                # --- TODOS LOS SELECTORES AHORA SON XPATH ---
                'name': hotel.xpath(".//div[@data-automation='hotel-card-title']//a/text()").get("").strip(),
                'rating': hotel.xpath(".//span[@data-automation='bubbleRatingValue']/text()").get(),
                'review_count': self._extract_review_count(hotel),
                'price': hotel.xpath(".//div[contains(@class, 'ExdWw')]//div[contains(@class, 'OgHoE')]/text()").get(),
                'ai_description': hotel.xpath(".//span[contains(@class, 'AWdfh')]/text()").get(),
                'badges': hotel.xpath(".//div[contains(@class, 'xARtZ')]/text()").getall(),
                'url': self._extract_hotel_url(hotel, response.url),
                'image_url': self._extract_image_url(hotel),
                'position': self.hotels_extracted + 1,
                'scraped_from_page': response.url
            }
            
            self.hotels_extracted += 1
            self.logger.info(f"✅ Hotel #{self.hotels_extracted}: {hotel_data['name']}")
            yield hotel_data
        
        # Paginación
        next_page_url = response.xpath("//a[@aria-label='Next page']/@href").get()
        if next_page_url and self.hotels_extracted < self.target_hotels:
            self.logger.info(f"➡️ Siguiente página encontrada.")
            yield scrapy.Request(
                url=response.urljoin(next_page_url), 
                callback=self.parse, 
                meta={
                    'playwright': True,
                    'playwright_page_methods': [
                        PageMethod('wait_for_selector', 
                                   "//li[contains(@class, 'stFPg')]//div[@data-automation='hotel-card-title']//a",
                                   timeout=60000),
                    ],
                }
            )
        else:
            self.logger.info(f"🏁 No se encontraron más páginas. Total extraído: {self.hotels_extracted}")
    
    def _extract_review_count(self, hotel):
        review_text = hotel.xpath(".//div[@data-automation='bubbleReviewCount']//span/text()").get()
        if review_text:
            match = re.search(r'([\d,.]+)', review_text)
            if match:
                return int(match.group(1).replace(',', '').replace('.', ''))
        return 0
    
    def _extract_hotel_url(self, hotel, base_url):
        relative_url = hotel.xpath(".//div[@data-automation='hotel-card-title']//a/@href").get()
        if relative_url:
            return urljoin(base_url, relative_url)
        return None
    
    def _extract_image_url(self, hotel):
        srcset = hotel.xpath(".//picture[contains(@class, 'NhWcC')]//img/@srcset").get()
        if srcset:
            return srcset.split(',')[-1].strip().split(' ')[0]
        return hotel.xpath(".//picture[contains(@class, 'NhWcC')]//img/@src").get()
    
    def closed(self, reason):
        self.logger.info("=" * 60)
        self.logger.info(f"🏁 SCRAPING FINALIZADO")
        self.logger.info(f"📊 Total de hoteles extraídos: {self.hotels_extracted}/{self.target_hotels}")
        if self.target_hotels > 0:
            percentage = (self.hotels_extracted / self.target_hotels) * 100
            self.logger.info(f"✅ Porcentaje completado: {percentage:.1f}%")
        self.logger.info("=" * 60)