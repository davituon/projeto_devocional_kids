
# config.py — Devocional Eu & Deus Kids
from pathlib import Path

# ── DIRETÓRIO BASE ──
BASE_DIR = Path(__file__).parent

# ── PASTAS ──
ASSETS_DIR = BASE_DIR / 'assets'
PASTA_PDF  = BASE_DIR / 'output' / 'pdf'
PASTA_IMG  = BASE_DIR / 'output' / 'jpg'
FONTES_DIR = BASE_DIR / 'assets' / 'fontes'
DATA_FILE  = BASE_DIR / 'data'   / 'devocionais.json'

# ── ASSETS PRINCIPAIS ──
LOGO_PATH  = ASSETS_DIR / '7.png'
FUNDO_PATH = ASSETS_DIR / 'fundo.jpg'

# ── CRIAR PASTAS SE NÃO EXISTIREM ──
for pasta in [PASTA_PDF, PASTA_IMG, ASSETS_DIR, FONTES_DIR,
              DATA_FILE.parent]:
    pasta.mkdir(parents=True, exist_ok=True)

# ── SERVIDOR ──
HOST  = '0.0.0.0'
PORT  = 5000
DEBUG = True