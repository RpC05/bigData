import json
import os
from datetime import datetime
from collections import defaultdict

class ScrapingMonitor:
    """Monitor para trackear el progreso y estadísticas del scraping"""
    
    def __init__(self, log_file='scraping_log.json'):
        self.log_file = log_file
        self.stats = defaultdict(int)
        self.errors = []
        self.start_time = datetime.now()
    
    def log_item_scraped(self, item_type):
        """Registrar item scraped"""
        self.stats[f'{item_type}_scraped'] += 1
        self.stats['total_items'] += 1
    
    def log_error(self, error_type, url, message):
        """Registrar error"""
        self.errors.append({
            'type': error_type,
            'url': url,
            'message': message,
            'timestamp': datetime.now().isoformat()
        })
        self.stats['total_errors'] += 1
    
    def log_request(self, url, status_code):
        """Registrar request"""
        self.stats['total_requests'] += 1
        self.stats[f'status_{status_code}'] += 1
    
    def get_summary(self):
        """Obtener resumen del scraping"""
        duration = (datetime.now() - self.start_time).total_seconds()
        
        return {
            'duration_seconds': duration,
            'items_per_second': self.stats['total_items'] / duration if duration > 0 else 0,
            'statistics': dict(self.stats),
            'errors_count': len(self.errors),
            'start_time': self.start_time.isoformat(),
            'end_time': datetime.now().isoformat()
        }
    
    def save_log(self):
        """Guardar log completo"""
        log_data = {
            'summary': self.get_summary(),
            'errors': self.errors,
            'detailed_stats': dict(self.stats)
        }
        
        with open(self.log_file, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, indent=2)
    
    def print_summary(self):
        """Imprimir resumen en consola"""
        summary = self.get_summary()
        print("\n" + "="*50)
        print("📊 RESUMEN DE SCRAPING")
        print("="*50)
        print(f"⏱️  Duración: {summary['duration_seconds']:.2f} segundos")
        print(f"📦 Items totales: {self.stats['total_items']}")
        print(f"🚀 Velocidad: {summary['items_per_second']:.2f} items/segundo")
        print(f"🌐 Requests totales: {self.stats['total_requests']}")
        print(f"❌ Errores: {summary['errors_count']}")
        print("="*50)