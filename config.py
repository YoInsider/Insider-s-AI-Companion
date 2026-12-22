import os
from pathlib import Path
from dotenv import load_dotenv


load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

CAPTURE_HOTKEY = "f8"
SCREEN_MONITOR_INDEX = 2  # 1 = Monitor principal (onde os jogos rodam)
RESIZE_WIDTH = 1280
RESIZE_HEIGHT = 720

# Configurações de Captura e Buffer
CAPTURE_INTERVAL = 2.5        # Segundos entre cada print
FRAME_BUFFER_SIZE = 6         # Quantidade de frames cronológicos mantidos no histórico
MOTION_THRESHOLD = 20.0       # Limiar de variação média de pixels para acionar a API
                               # 18 = qualquer movimento de câmera dispara
                               # 30 = só mudanças realmente bruscas (início de luta, morte, etc.)
                               # Aumente se ainda estiver chamando a API vezes demais
COOLDOWN_SECONDS = 5.0        # Tempo de espera após FALAR antes de permitir novo comentário
SILENCIO_COOLDOWN = 20.0      # Tempo de espera após retornar SILENCIO antes de chamar a API de novo
                               # Evita enviar 6 imagens para a API repetidamente durante gameplay normal
STARTUP_GRACE_PERIOD = 5.0    # Segundos de espera inicial para dar tempo de focar no jogo


# Modelos do Gemini e Timeouts
# Ordem: do mais rápido/estável para o fallback
GEMINI_MODELS = [
    "gemini-3.5-flash-lite",   # ~0.8s — mais rápido, sem thinking
    "gemini-3.5-flash",        # ~2.7s — qualidade superior, sem thinking
    "gemini-3.1-flash-lite",   # ~2.2s — fallback estável
    "gemini-2.5-flash",        # último recurso: excelente, mas cota gratuita de 20 req/dia
]
# Modelos que suportam ThinkingConfig (raciocínio interno).
# Nesses modelos é obrigatório desativar o thinking para evitar
# que os tokens de raciocínio consumam o budget e trunquem a resposta.
GEMINI_THINKING_MODELS = {"gemini-2.5-flash", "gemini-3.5-flash", "gemini-3.7-flash", "gemini-3.8-flash"}
GEMINI_TIMEOUT_SECONDS = 20.0  # Timeout ágil por modelo

ASSETS_DIR = BASE_DIR / "assets"
AVATAR_DIR = ASSETS_DIR / "avatar"
TEMP_DIR = BASE_DIR / "temp"

TEMP_DIR.mkdir(parents=True, exist_ok=True)
AVATAR_DIR.mkdir(parents=True, exist_ok=True)