# Insider's AI Companion

Um companheiro de IA em tempo real para gameplay que monitora sua tela continuamente, detecta mudanças relevantes de cena, gera comentários curtos e sarcásticos usando **Google Gemini**, converte a fala com **Edge TTS + RVC (Applio)** e exibe um **avatar animado em overlay** sobre o jogo.

## Funcionalidades

- **Captura contínua em buffer cronológico**: captura frames da tela em intervalos configuráveis (`CAPTURE_INTERVAL`) mantendo um histórico deslizante (`FRAME_BUFFER_SIZE`) para dar contexto temporal à IA.
- **Detecção inteligente de movimento**: analisa a variação de pixels entre frames (`SceneChangeDetector`) para evitar chamadas desnecessárias à API em cenas estáticas.
- **Visão computacional com fallback de modelos**: envia os frames recentes para a API do Google Gemini com alternância automática entre modelos em caso de timeout ou erro.
- **Síntese de voz com conversão RVC**: gera a fala em português via `edge-tts` e aplica conversão de voz RVC via subprocesso isolado do **Applio** (com fallback automático para o áudio base do Edge TTS caso o modelo ou o Applio não estejam disponíveis).
- **Avatar Overlay em PyQt6**: janela transparente, sem bordas, sempre no topo e arrastável com o mouse, alternando entre os estados `idle` e `talking` em sincronia com o áudio.

## Estrutura do Projeto

```text
Insider's AI Companion/
├── main.py              # Ponto de entrada, loops de captura/análise e inicialização da UI
├── config.py            # Configurações de captura, thresholds, cooldowns e modelos Gemini
├── src/
│   ├── capture.py       # Captura de tela com mss e detecção de janela ativa
│   ├── motion.py        # Detector de mudança de cena entre frames
│   ├── vision.py        # Integração com a API do Google Gemini (com timeout e fallback)
│   ├── prompts.py       # Prompt de personalidade e regras do comentarista
│   └── audio.py         # Geração de áudio (Edge TTS) e conversão de voz (RVC / Applio)
├── ui/
│   └── overlay.py       # Janela flutuante do avatar (PyQt6 + pygame)
├── assets/
│   ├── avatar/          # Sprites do avatar (idle.png e talking.png)
│   └── voices/          # Modelos RVC (.pth e .index)
├── .env.example         # Modelo de variáveis de ambiente
└── requirements.txt     # Dependências Python
```

## Pré-requisitos

- **Python 3.10+** (Windows recomendado)
- Uma chave de API do [Google AI Studio (Gemini)](https://aistudio.google.com/apikey)
- *(Opcional)* **Applio** instalado em `C:/Applio` para conversão de voz RVC. Sem ele, o projeto funciona normalmente usando a voz do Edge TTS.

## Instalação e Configuração

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/YoInsider/Insider-s-AI-Companion.git
   cd Insider-s-AI-Companion
   ```

2. **Crie um ambiente virtual (opcional, recomendado) e instale as dependências:**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure as variáveis de ambiente:**
   Copie o arquivo `.env.example` para `.env` e preencha sua chave da API do Gemini:
   ```bash
   copy .env.example .env
   ```
   ```env
   GEMINI_API_KEY=sua_chave_api_aqui
   ```

4. **Ajuste as configurações em `config.py` (opcional):**
   - `SCREEN_MONITOR_INDEX`: índice do monitor a ser capturado (`1` para o monitor principal, `2` para o secundário).
   - `MOTION_THRESHOLD`: sensibilidade da detecção de mudança de cena (valores maiores reduzem a frequência de chamadas à API).
   - `CAPTURE_INTERVAL`, `COOLDOWN_SECONDS` e `SILENCIO_COOLDOWN`: controle de frequência dos comentários.
   - `GEMINI_MODELS`: lista de modelos em ordem de prioridade/fallback.

## Como Usar

Execute o script principal:

```bash
python main.py
```

- O avatar aparecerá no canto superior esquerdo da tela e pode ser arrastado livremente com o botão esquerdo do mouse.
- Após o período inicial (`STARTUP_GRACE_PERIOD`), a IA começará a acompanhar o monitor configurado e comentar eventos relevantes.
- Para encerrar, pressione `Ctrl+C` no terminal.
