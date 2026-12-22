from collections import deque
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FuturesTimeoutError
from PIL import Image
import config
from src.prompts import GAMEPLAY_COMENTADOR_PROMPT
from google import genai
from google.genai import types


class VisionAgent:
    def __init__(self, api_key: str = config.GEMINI_API_KEY):
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY não foi encontrada! Verifique seu arquivo .env"
            )

        self.client = genai.Client(api_key=api_key)
        self.models = config.GEMINI_MODELS

        # Configuração de request que desativa o automatic function calling.
        # Isso elimina os avisos "Direct use of AFC in Models.generate_content is not recommended"
        self._afc_disabled = types.AutomaticFunctionCallingConfig(disable=True)

    def _request_gemini(self, model_name: str, contents: list) -> str:
        # ThinkingConfig só é suportado por modelos com capacidade de raciocínio interno.
        # Modelos como gemini-3.5-flash-lite retornam 400 INVALID_ARGUMENT se receber esse param.
        # Neste conjunto de modelos, desativar o thinking é OBRIGATÓRIO: sem isso os tokens de
        # raciocínio consomem o budget e a resposta real fica truncada (2 palavras cortadas).
        cfg_kwargs = dict(
            system_instruction=GAMEPLAY_COMENTADOR_PROMPT,
            max_output_tokens=100,  # 12 palavras em PT-BR raramente passam de 20 tokens
            temperature=0.7,
            automatic_function_calling=self._afc_disabled,
        )
        if model_name in config.GEMINI_THINKING_MODELS:
            cfg_kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=0)

        response = self.client.models.generate_content(
            model=model_name,
            contents=contents,
            config=types.GenerateContentConfig(**cfg_kwargs),
        )
        return response.text.strip()


    def analyze_frames(self, frame_snapshot: list[Image.Image]) -> str:
        """
        Analisa uma lista de frames cronológicos (do mais antigo ao mais recente).

        Args:
            frame_snapshot: Lista de até 6 frames em ordem cronológica (T-n...T-0).
        """
        if not frame_snapshot:
            return "SILENCIO"

        try:
            # Monta o conteúdo: apenas os frames em ordem cronológica
            contents: list = []
            total = len(frame_snapshot)
            for i, img in enumerate(frame_snapshot):
                # Otimiza o tamanho antes de enviar para a API
                optimized = img.copy()
                optimized.thumbnail((800, 800), Image.Resampling.LANCZOS)
                contents.append(optimized)

            for model_name in self.models:
                print(f"🧠 Tentando análise com o modelo: {model_name}...")

                with ThreadPoolExecutor(max_workers=1) as executor:
                    future = executor.submit(self._request_gemini, model_name, contents)
                    try:
                        result_text = future.result(timeout=config.GEMINI_TIMEOUT_SECONDS)
                        print(f"✅ Resposta obtida com sucesso via {model_name}!")
                        return result_text

                    except FuturesTimeoutError:
                        print(
                            f"⏱️ [Timeout]: {model_name} demorou mais de {config.GEMINI_TIMEOUT_SECONDS}s. "
                            "Alternando modelo..."
                        )
                        continue
                    except Exception as err:
                        print(f"⚠️ [Erro no {model_name}]: {err}. Tentando próximo modelo...")
                        continue

            print("❌ Todos os modelos do Gemini falharam ou estouraram o tempo de resposta.")
            return "SILENCIO"

        except Exception as e:
            print(f"[Erro no VisionAgent]: {e}")
            return "SILENCIO"
