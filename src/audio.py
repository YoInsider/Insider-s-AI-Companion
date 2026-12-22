import asyncio
from pathlib import Path
import os
import time
import edge_tts
import glob
import subprocess
import config
import pygame

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

class TextToSpeechEngine:
    def __init__(self):
        if not pygame.mixer.get_init():
            pygame.mixer.init()

        self.default_edge_voice = "pt-BR-ThalitaNeural"
        self.edge_rate = "-13%"
        # self.edge_pitch = "5Hz"

        self.model_path = (
            config.ASSETS_DIR / "voices" / "Kindred" / "kindred_ovelha.pth"
        )
        self.model_index = (
            config.ASSETS_DIR / "voices" / "Kindred" / "added_IVF190_Flat_nprobe_1_kindred_ovelha_v2.index"
        )

    def is_playing(self) -> bool:
        return pygame.mixer.music.get_busy()

    async def _generate_edge_tts(self, text: str, output_path: Path):
        communicate = edge_tts.Communicate(text, self.default_edge_voice, rate=self.edge_rate)
        await communicate.save(str(output_path))

    def convert_rvc_subprocess(self, input_audio: Path, output_audio: Path) -> Path:
        if not self.model_path.exists():
            print("⚠️ Modelo .pth não encontrado. Usando áudio base do EdgeTTS.")
            return input_audio

        try:
            print("🎭 Convertendo voz via processo isolado (RVC)...")

            applio_dir = Path(r"C:/Applio")
            python_exe = applio_dir / "env" / "python.exe"
            applio_core = applio_dir / "core.py"

            index_arg = str(self.model_index.resolve()) if self.model_index.exists() else ""

            cmd = [
                str(python_exe),
                str(applio_core),
                "infer",
                "--input-path",
                str(input_audio.resolve()),
                "--output-path",
                str(output_audio.resolve()),
                "--pth-path",
                str(self.model_path.resolve()),
                "--index-path",
                index_arg,
                "--f0-method",
                "fcpe",
                "--pitch",
                "2",
                "--index-rate",
                "0.9",
                "--protect",
                "0.5"
            ]

            subprocess.run(
                cmd,
                check=True,
                cwd=str(applio_dir),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return output_audio

        except Exception as e:
            print(f"⚠️ Falha no subprocesso RVC ({e}). Usando áudio base do EdgeTTS.")
            return input_audio

    def generate_and_play(self, text: str) -> Path | None:
        # Usa timestamp para evitar colisão de arquivos em comentários rápidos
        ts = int(time.time() * 1000)
        temp_base_file  = config.TEMP_DIR / f"speech_{ts}.mp3"
        temp_final_file = config.TEMP_DIR / f"speech_{ts}_rvc.wav"

        # Limpa arquivos temporários antigos de execuções anteriores
        self._cleanup_old_temp_files()

        print(f"🔊 Falando: '{text}'")

        try:
            asyncio.run(self._generate_edge_tts(text, temp_base_file))

            final_audio = self.convert_rvc_subprocess(
                temp_base_file, temp_final_file
            )

            if temp_base_file.exists():
                try:
                    os.remove(temp_base_file)
                except Exception:
                    pass

            return final_audio

        except Exception as e:
            print(f"[Erro de áudio]: {e}")
            return None

    def _cleanup_old_temp_files(self):
        """Remove arquivos de speech temporários com mais de 60 segundos."""
        try:
            now = time.time()
            patterns = ["speech_*.mp3", "speech_*_rvc.wav"]
            for pattern in patterns:
                for f in glob.glob(str(config.TEMP_DIR / pattern)):
                    if now - os.path.getmtime(f) > 60:
                        os.remove(f)
        except Exception:
            pass

if __name__ == "__main__":
    text = "Meu deus do ceu"
    voice = TextToSpeechEngine()
    voice.generate_and_play(text)