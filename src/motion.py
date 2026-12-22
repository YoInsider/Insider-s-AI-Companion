from PIL import Image, ImageChops, ImageStat
import config


class SceneChangeDetector:
    def __init__(self, threshold: float = config.MOTION_THRESHOLD):
        self.threshold = threshold
        self._last_frame = None
        self._is_initialized = False  # Evita disparo falso no primeiro frame

    def feed(self, current_image: Image.Image) -> bool:
        """
        Alimenta um novo frame e retorna True se houve mudança significativa.

        Estratégia:
        - No primeiro frame: só inicializa a referência, retorna False.
          Isso evita o disparo imediato ao iniciar o script (quando o VS Code está na tela).
        - Frames subsequentes: compara contra o frame anterior.
          A referência é SEMPRE atualizada, independente do resultado.
          Isso garante que a IA sempre compare frames recentes entre si
          e nunca fique comparando o frame atual contra uma referência de minutos atrás.
        """
        small_current = current_image.resize((128, 128)).convert("L")

        if not self._is_initialized:
            self._last_frame = small_current
            self._is_initialized = True
            return False  # Não dispara no primeiro frame

        diff = ImageChops.difference(small_current, self._last_frame)
        stat = ImageStat.Stat(diff)
        mean_diff = stat.mean[0]

        # SEMPRE atualiza a referência — isso é o fix crítico do bug original
        self._last_frame = small_current

        return mean_diff >= self.threshold

    def reset(self):
        """Reinicia o detector (útil quando se sabe que a tela mudou completamente)."""
        self._last_frame = None
        self._is_initialized = False
