# --- IDENTIFICACIÓN DEL BOT ---
BOT_NAME = "tripadvisor_scraper"
SPIDER_MODULES = ["tripadvisor_scraper.spiders"]
NEWSPIDER_MODULE = "tripadvisor_scraper.spiders"
ROBOTSTXT_OBEY = False

# --- CONFIGURACIÓN PARA USAR PLAYWRIGHT (EL NAVEGADOR) ---
# Esto le dice a Scrapy que use Playwright para CUALQUIER petición http o https
DOWNLOAD_HANDLERS = {
    "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
    "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
}
# Esto es necesario para que Playwright funcione con Scrapy
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
PLAYWRIGHT_LAUNCH_OPTIONS = {
    "headless": False
}

# --- MIDDLEWARES (LOS "INSPECTORES") ---
# Ahora este diccionario solo contiene middlewares, como debe ser
DOWNLOADER_MIDDLEWARES = {
   'tripadvisor_scraper.middlewares.RandomUserAgentMiddleware': 400,
   'scrapy_fake_useragent.middleware.RandomUserAgentMiddleware': None, # Desactivado
   "tripadvisor_scraper.middlewares.TripadvisorScraperDownloaderMiddleware": 543,
   "tripadvisor_scraper.middlewares.CustomRetryMiddleware": 544,
   "tripadvisor_scraper.middlewares.HeadersMiddleware": 545,
}
SPIDER_MIDDLEWARES = {
   "tripadvisor_scraper.middlewares.TripadvisorScraperSpiderMiddleware": 543,
}

# --- PIPELINES (EL PROCESO DE GUARDADO) ---
ITEM_PIPELINES = {
   "tripadvisor_scraper.pipelines.DataCleanerPipeline": 200,
   "tripadvisor_scraper.pipelines.JsonWriterPipeline": 300,
}

# --- CONFIGURACIÓN DE DELAYS Y ANTI-BLOQUEO ---
DOWNLOAD_DELAY = 8
RANDOMIZE_DOWNLOAD_DELAY = True
CONCURRENT_REQUESTS = 1
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 5
AUTOTHROTTLE_MAX_DELAY = 90
AUTOTHROTTLE_DEBUG = True
COOKIES_ENABLED = False
RETRY_TIMES = 3
RETRY_HTTP_CODES = [429, 500, 502, 503, 504]

# --- LISTA DE USER AGENTS PARA TU MIDDLEWARE PERSONALIZADO ---
USER_AGENTS = [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/108.0.0.0 Safari/537.36',
]

# --- OTRAS CONFIGURACIONES ---
LOG_LEVEL = 'INFO'
LOG_FILE = 'logs/tripadvisor_scraper.log'
HTTPCACHE_ENABLED = False
FEED_EXPORT_ENCODING = "utf-8"