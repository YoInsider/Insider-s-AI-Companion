import ctypes
from PIL import Image
import mss
import config

def get_active_window_title() -> str:
    """Retorna o título da janela ativa no Windows para dar contexto à IA."""
    try:
        user32 = ctypes.windll.user32
        hwnd = user32.GetForegroundWindow()
        if not hwnd:
            return ""
        length = user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return ""
        buf = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buf, length + 1)
        return buf.value.strip()
    except Exception:
        return ""

class ScreenCapture:
    def __init__(self, monitor_index: int = config.SCREEN_MONITOR_INDEX):
        self.monitor_index = monitor_index

    def capture_frame(self, resize: tuple[int, int] | None = (config.RESIZE_WIDTH, config.RESIZE_HEIGHT)) -> Image.Image | None:
        try:
            with mss.MSS() as sct:
                # Se o índice do monitor for inválido, usa o monitor principal (1) ou padrão (0)
                if self.monitor_index < 1 or self.monitor_index >= len(sct.monitors):
                    target_monitor = sct.monitors[1] if len(sct.monitors) > 1 else sct.monitors[0]
                else:
                    target_monitor = sct.monitors[self.monitor_index]

                sct_image = sct.grab(target_monitor)
                img = Image.frombytes("RGB", sct_image.size, sct_image.bgra, "raw", "BGRX")

                if resize:
                    img = img.resize(resize, Image.Resampling.LANCZOS)

                return img
        except Exception as e:
            # Em caso de tela bloqueada, UAC ou transição de tela exclusiva
            print(f"⚠️ [ScreenCapture]: Falha momentânea ao capturar tela: {e}")
            return None

    def capture_and_save(self, filepath: str = str(config.TEMP_DIR / "last_capture.jpg")) -> str | None:
        img = self.capture_frame()
        if img is not None:
            img.save(filepath, quality=85)
            return filepath
        return None