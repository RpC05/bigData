#!/usr/bin/env python3
import sys
import time
import random
import subprocess
import json
import os
from datetime import datetime

class MassiveTripAdvisorScraper:
    """Scraper masivo con reintentos y pausas inteligentes"""
    
    def __init__(self, url):
        self.url = url
        self.session_count = 0
        self.total_items = 0
        self.start_time = datetime.now()
        
    def run_scraping_session(self, resume=False):
        """Ejecutar una sesión de scraping"""
        self.session_count += 1
        print(f"\n🚀 SESIÓN {self.session_count} - {datetime.now().strftime('%H:%M:%S')}")
        
        cmd = [
            'scrapy', 'crawl', 'tripadvisor',
            '-a', f'url={self.url}',
            '-a', f'resume={resume}',
            '-s', 'LOG_LEVEL=INFO',
            '-s', 'DOWNLOAD_DELAY=15',
            '-s', 'CONCURRENT_REQUESTS=1',
            '-s', 'RETRY_TIMES=1',
            '-s', 'RANDOMIZE_DOWNLOAD_DELAY=True'
        ]
        
        # Ejecutar scrapy
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        # Analizar resultado
        if "403 Forbidden" in result.stderr or "429" in result.stderr:
            print("⚠️  Detectado bloqueo temporal")
            return 'blocked'
        elif "No hay más páginas" in result.stdout:
            print("✅ Extracción completada!")
            return 'completed'
        else:
            # Contar items extraídos
            import re
            items_match = re.search(r'Scraped (\d+) items', result.stderr)
            if items_match:
                items = int(items_match.group(1))
                self.total_items += items
                print(f"📊 Items en esta sesión: {items} | Total: {self.total_items}")
            return 'partial'
    
    def smart_wait(self, reason):
        """Espera inteligente basada en el motivo"""
        if reason == 'blocked':
            # Espera larga si hay bloqueo
            wait_time = random.uniform(300, 600)  # 5-10 minutos
            print(f"⏸️  Pausa larga: {wait_time/60:.1f} minutos...")
        else:
            # Pausa normal entre sesiones
            wait_time = random.uniform(60, 180)  # 1-3 minutos
            print(f"⏸️  Pausa normal: {wait_time:.0f} segundos...")
        
        # Mostrar cuenta regresiva
        for i in range(int(wait_time), 0, -1):
            print(f"\r⏳ Esperando: {i} segundos...", end='')
            time.sleep(1)
        print("\r" + " " * 50 + "\r", end='')
    
    def run(self):
        """Ejecutar scraping masivo con reintentos"""
        print("🏨 INICIANDO SCRAPING MASIVO DE TRIPADVISOR")
        print(f"📍 URL: {self.url}")
        print("=" * 60)
        
        resume = False
        consecutive_blocks = 0
        
        while True:
            # Ejecutar sesión
            status = self.run_scraping_session(resume)
            
            if status == 'completed':
                print("\n🎉 ¡EXTRACCIÓN COMPLETA!")
                break
            elif status == 'blocked':
                consecutive_blocks += 1
                if consecutive_blocks >= 3:
                    print("\n❌ Demasiados bloqueos consecutivos. Intenta más tarde.")
                    break
                self.smart_wait('blocked')
                resume = True
            else:
                consecutive_blocks = 0
                self.smart_wait('normal')
                resume = True
        
        # Resumen final
        duration = (datetime.now() - self.start_time).total_seconds() / 60
        print(f"\n📈 RESUMEN FINAL:")
        print(f"   - Duración total: {duration:.1f} minutos")
        print(f"   - Sesiones ejecutadas: {self.session_count}")
        print(f"   - Items totales: {self.total_items}")
        print(f"   - Velocidad: {self.total_items/duration:.1f} items/minuto")

if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "https://www.tripadvisor.com.pe/Hotels-g294316-Lima_Lima_Region-Hotels.html"
    
    scraper = MassiveTripAdvisorScraper(url)
    try:
        scraper.run()
    except KeyboardInterrupt:
        print("\n\n⚠️  Scraping interrumpido por el usuario")
        print("Puedes resumir ejecutando el mismo comando")