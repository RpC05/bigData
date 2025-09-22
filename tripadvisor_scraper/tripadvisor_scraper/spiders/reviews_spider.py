import scrapy
import json
from urllib.parse import urljoin, urlparse
import re

class ReviewsSpider(scrapy.Spider):
    name = 'reviews'
    allowed_domains = ['tripadvisor.com']
    
    custom_settings = {
        'DOWNLOAD_DELAY': 2,
        'CONCURRENT_REQUESTS': 1,
        'FEED_FORMAT': 'json',
        'FEED_URI': 'reviews_%(time)s.json'
    }
    
    def __init__(self, place_url=None, max_reviews=100, *args, **kwargs):
        super(ReviewsSpider, self).__init__(*args, **kwargs)
        self.max_reviews = int(max_reviews)
        self.reviews_collected = 0
        if place_url:
            self.start_urls = [place_url]
    
    def parse(self, response):
        """Parser principal para extraer reviews"""
        
        # Información del lugar
        place_info = {
            'name': response.css('h1[data-automation*="name"]::text').get(),
            'type': self.detect_place_type(response.url),
            'url': response.url
        }
        
        # Extraer reviews de la página actual
        reviews = response.css('div[data-automation="reviewCard"], div.Dq9MAugU')
        
        for review in reviews:
            if self.reviews_collected >= self.max_reviews:
                return
            
            review_data = self.extract_review_data(review)
            review_data.update({
                'place': place_info,
                'review_number': self.reviews_collected + 1
            })
            
            yield review_data
            self.reviews_collected += 1
        
        # Buscar el botón "Más" o siguiente página
        if self.reviews_collected < self.max_reviews:
            next_button = response.css('a.ui_button.nav.next::attr(href)').get()
            if next_button:
                yield response.follow(next_button, self.parse)
    
    def extract_review_data(self, review):
        """Extraer datos detallados de cada review"""
        
        # Rating (burbujas)
        rating_elem = review.css('svg[aria-label*="burbujas"]::attr(aria-label)').get()
        rating = None
        if rating_elem:
            rating_match = re.search(r'(\d+(?:,\d+)?)', rating_elem)
            if rating_match:
                rating = float(rating_match.group(1).replace(',', '.'))
        
        # Información del reviewer
        reviewer_elem = review.css('a.ui_header_link')
        reviewer_name = reviewer_elem.css('::text').get()
        reviewer_profile = reviewer_elem.css('::attr(href)').get()
        
        # Contribuciones del reviewer
        contributions = review.css('span.yRNgz::text').get()
        
        # Fecha
        date = review.css('span.teHYY._R.Me.S4.H3::text').get()
        if not date:
            date = review.css('div.bcaHz span::text').get()
        
        # Título y texto
        title = review.css('div.KgQgP.MC._S.b.S6.H5._a::text').get()
        if not title:
            title = review.css('a.Qwuub span.yCeTE::text').get()
        
        # Texto completo del review
        review_text_parts = review.css('q.QewHA span::text').getall()
        if not review_text_parts:
            review_text_parts = review.css('q.H4 span::text').getall()
        review_text = ' '.join(review_text_parts)
        
        # Tipo de viaje
        trip_type = review.css('span.eHSjO::text').get()
        
        # Fecha de estadía
        stay_date = review.css('span.teHYY::text').getall()
        stay_date = stay_date[1] if len(stay_date) > 1 else None
        
        # Votos útiles
        helpful_votes = review.css('span.hzzSG span::text').get()
        if helpful_votes:
            helpful_match = re.search(r'(\d+)', helpful_votes)
            helpful_votes = int(helpful_match.group(1)) if helpful_match else 0
        
        # Respuesta del propietario
        owner_response = None
        response_section = review.css('div.prw_reviews_hotel_review_resp')
        if response_section:
            owner_response = {
                'text': response_section.css('span.sT5Jb::text').get(),
                'date': response_section.css('span.teHYY::text').get(),
                'responder': response_section.css('div.nqzLK::text').get()
            }
        
        return {
            'rating': rating,
            'title': title,
            'text': review_text,
            'date': date,
            'reviewer': {
                'name': reviewer_name,
                'profile_url': reviewer_profile,
                'contributions': contributions
            },
            'trip_type': trip_type,
            'stay_date': stay_date,
            'helpful_votes': helpful_votes,
            'owner_response': owner_response
        }
    
    def detect_place_type(self, url):
        """Detectar si es hotel, restaurante o atracción"""
        if '/Hotel_Review-' in url:
            return 'hotel'
        elif '/Restaurant_Review-' in url:
            return 'restaurant'
        elif '/Attraction_Review-' in url:
            return 'attraction'
        return 'unknown'