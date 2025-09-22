# Crear monitor.py
import json
import os

def check_progress():
    if os.path.exists('scraping_progress.json'):
        with open('scraping_progress.json', 'r') as f:
            progress = json.load(f)
            print(f"✅ Procesados: {len(progress['processed'])}")
            print(f"❌ Fallidos: {len(progress['failed'])}")
            print(f"🕒 Última actualización: {progress['timestamp']}")
    
    # Contar items en output
    output_files = os.listdir('output/hotels/')
    total_items = 0
    for file in output_files:
        if file.endswith('.json'):
            with open(f'output/hotels/{file}', 'r') as f:
                data = json.load(f)
                total_items += len(data)
    
    print(f"📦 Total items extraídos: {total_items}")

if __name__ == "__main__":
    check_progress()