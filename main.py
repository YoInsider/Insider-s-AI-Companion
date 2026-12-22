import sys
import time
import threading
from collections import deque
import config
from PyQt6.QtWidgets import QApplication
from ui.overlay import AvatarOverlay
from src.capture import ScreenCapture
from src.vision import VisionAgent
from src.audio import TextToSpeechEngine
from src.motion import SceneChangeDetector

# ─── Instâncias Globais ────────────────────────────────────────────────────────
grabber   = ScreenCapture()
vision    = VisionAgent()
audio     = TextToSpeechEngine()
detector  = SceneChangeDetector()

# Buffer deslizante de frames cronológicos: mantém os últimos N frames capturados
frame_buffer: deque = deque(maxlen=config.FRAME_BUFFER_SIZE)

_buffer_lock      = threading.Lock()
_is_processing    = False
_last_comment_at  = 0.0   # Timestamp da última fala
_last_silencio_at = 0.0   # Timestamp do último SILENCIO retornado pela IA
_startup_time     = time.monotonic()


# ─── Thread 1: Captura Contínua ──────────────────────────────────────────────
def capture_loop():
    """
    Captura frames a cada CAPTURE_INTERVAL segundos de forma contínua e ininterrupta.
    Não para por causa de audio, processamento ou qualquer outro estado.
    Garante que o buffer sempre reflita os últimos N snapshots reais da tela.
    """
    while True:
        try:
            frame = grabber.capture_frame()
            if frame is not None:
                with _buffer_lock:
                    frame_buffer.append(frame)
        except Exception as e:
            print(f"[Erro na captura]: {e}")
        finally:
            time.sleep(config.CAPTURE_INTERVAL)


# ─── Thread 2: Detecção de Eventos e Comentário ──────────────────────────────
def analysis_loop(avatar: AvatarOverlay):
    """
    Verifica a cada CAPTURE_INTERVAL se houve mudança significativa na tela
    e, se sim, dispara a análise de visão e a geração de áudio.
    """
    global _is_processing, _last_comment_at

    print("🤖 IA Automática de Gameplay Iniciada! Pressione Ctrl+C no terminal para parar.")

    while True:
        try:
            time.sleep(config.CAPTURE_INTERVAL)

            # ── Grace period: aguarda o usuário trocar para o jogo antes de começar ──
            elapsed = time.monotonic() - _startup_time
            if elapsed < config.STARTUP_GRACE_PERIOD:
                continue

            # ── Cooldown: não comenta enquanto o áudio ainda está tocando ou logo após ──
            cooldown_ok = (time.monotonic() - _last_comment_at) >= config.COOLDOWN_SECONDS
            if _is_processing or audio.is_playing() or not cooldown_ok:
                continue

            # ── SILENCIO cooldown: após uma resposta trivial, evita chamar a API de novo ──
            # Cada chamada envia até 6 imagens para a API — caro mesmo quando retorna SILENCIO
            silencio_ok = (time.monotonic() - _last_silencio_at) >= config.SILENCIO_COOLDOWN
            if not silencio_ok:
                continue

            # ── Pega o frame mais recente para passar pelo detector de cena ──
            with _buffer_lock:
                if not frame_buffer:
                    continue
                latest_frame = frame_buffer[-1]
                # Tira um snapshot cronológico do buffer para enviar à IA
                snapshot = list(frame_buffer)

            # ── Detector: houve mudança brusca na tela? ──
            if not detector.feed(latest_frame):
                continue

            _is_processing = True

            # Executa análise em sub-thread para não bloquear este loop
            threading.Thread(
                target=_run_analysis,
                args=(avatar, snapshot),
                daemon=True,
            ).start()

        except Exception as e:
            print(f"[Erro no Loop de Análise]: {e}")
            _is_processing = False


def _run_analysis(avatar: AvatarOverlay, snapshot: list):
    """Processa os frames, gera o comentário e toca o áudio."""
    global _is_processing, _last_comment_at, _last_silencio_at
    try:
        comment = vision.analyze_frames(snapshot)

        if comment and "SILENCIO" not in comment.upper():
            print(f"💬 Comentário: {comment}")
            audio_file = audio.generate_and_play(comment)

            if audio_file and audio_file.exists():
                avatar.play_requested.emit(str(audio_file.resolve()))

            _last_comment_at = time.monotonic()
        else:
            # Registra o momento do SILENCIO para pausar as próximas chamadas à API
            _last_silencio_at = time.monotonic()
    except Exception as e:
        print(f"[Erro na Análise]: {e}")
    finally:
        _is_processing = False


# ─── Ponto de Entrada ─────────────────────────────────────────────────────────
def main():
    app = QApplication(sys.argv)
    avatar = AvatarOverlay()
    avatar.show()

    # Thread de captura: alimenta o buffer continuamente
    capture_thread = threading.Thread(target=capture_loop, daemon=True)
    capture_thread.start()

    # Thread de análise: detecta eventos e comenta
    analysis_thread = threading.Thread(target=analysis_loop, args=(avatar,), daemon=True)
    analysis_thread.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()