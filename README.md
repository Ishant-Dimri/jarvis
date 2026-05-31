# J.A.R.V.I.S. — Just A Rather Very Intelligent System

> *"At your service, Sir."*

A fully modular, production-ready, voice-activated AI assistant powered by
Anthropic Claude, with a cinematic voice, real-world action execution,
and Arduino/ESP32 hardware control.

---

## Directory Structure

```
jarvis/
├── main.py                   ← Entry point
├── requirements.txt
├── .env.example              ← Copy to .env and fill in keys
│
├── config/
│   └── settings.py           ← All config (reads from .env)
│
├── utils/
│   ├── logger.py             ← Rich-powered colour logger
│   ├── event_bus.py          ← Async pub/sub event bus
│   └── audio_utils.py        ← Playback + synthesised chimes
│
├── stt/
│   └── listener.py           ← Wake-word detection + STT (Whisper / Google)
│
├── brain/
│   └── llm.py                ← Anthropic Claude API + JARVIS persona
│
├── tts/
│   └── synthesizer.py        ← ElevenLabs → edge-tts → pyttsx3 fallback
│
├── actions/
│   ├── dispatcher.py         ← Routes action events to modules
│   ├── system_monitor.py     ← CPU / RAM / disk / battery (psutil)
│   ├── app_launcher.py       ← Cross-platform app launcher
│   └── web_fetcher.py        ← Weather + DuckDuckGo search
│
├── hardware/
│   └── serial_interface.py   ← Arduino / ESP32 serial comms (pyserial)
│
├── core/
│   └── assistant.py          ← Top-level orchestrator
│
├── assets/
│   └── arduino_jarvis.ino    ← Ready-to-upload Arduino sketch
│
└── temp/                     ← Auto-created TTS audio cache
```

---

## Quick Start (5 minutes)

### 1 — Clone / download the project

```bash
git clone https://github.com/yourname/jarvis.git
cd jarvis
```

### 2 — Create a virtual environment

```bash
# Python 3.10 or 3.11 recommended
python -m venv .venv

# macOS / Linux
source .venv/bin/activate

# Windows
.venv\Scripts\activate
```

### 3 — Install system audio dependencies

**Ubuntu / Debian:**
```bash
sudo apt update
sudo apt install portaudio19-dev python3-dev libespeak1 espeak mpg123
```

**macOS:**
```bash
brew install portaudio
```

**Windows:**
- PortAudio is bundled with the PyAudio wheel — no extra steps needed.
- If PyAudio fails: `pip install pipwin && pipwin install pyaudio`

### 4 — Install Python packages

```bash
pip install -r requirements.txt
```

### 5 — Configure your API keys

```bash
cp .env.example .env
```

Open `.env` in any text editor and fill in:

| Variable | Required | Where to get it |
|---|---|---|
| `ANTHROPIC_API_KEY` | **YES** | https://console.anthropic.com/ |
| `ELEVENLABS_API_KEY` | No (but recommended) | https://elevenlabs.io/ — free 10k chars/month |
| `OPENWEATHER_API_KEY` | No (weather disabled without it) | https://openweathermap.org/api |
| `PORCUPINE_ACCESS_KEY` | No (but gives best wake-word accuracy) | https://console.picovoice.ai/ |

### 6 — Validate your config

```bash
python main.py --check
```

### 7 — Test your voice

```bash
python main.py --tts-test
```

### 8 — Launch JARVIS

```bash
python main.py
```

Say **"Jarvis"** and wait for the activation chime and "Yes, Sir?" response.

---

## Voice Commands

JARVIS responds to natural language. No rigid syntax required.

| What you say | What happens |
|---|---|
| *"System status"* | Full CPU, RAM, disk, battery report |
| *"What's the weather in Tokyo?"* | Live weather from OpenWeatherMap |
| *"Search for quantum computing"* | DuckDuckGo instant answer |
| *"Open Chrome"* | Launches Google Chrome |
| *"Open VS Code"* | Launches Visual Studio Code |
| *"Activate the main relay"* | Sends `RELAY_MAIN_ON` to Arduino |
| *"Turn on the LED"* | Sends `LED_ON` to Arduino |
| *"Clear memory"* | Wipes conversation history |
| *"Shut down"* | Graceful offline shutdown |

---

## Hardware Setup (Arduino / ESP32)

### 1 — Upload the sketch

Open `assets/arduino_jarvis.ino` in the Arduino IDE and upload it to your board.

### 2 — Find your serial port

**Windows:** Open Device Manager → Ports (COM & LPT)  
**Linux:** `ls /dev/ttyUSB*` or `ls /dev/ttyACM*`  
**macOS:** `ls /dev/cu.*`

### 3 — Configure `.env`

```
SERIAL_ENABLED=true
SERIAL_PORT=COM3          # or /dev/ttyUSB0 on Linux
SERIAL_BAUD=9600
```

### 4 — Test the connection

```bash
python main.py --serial-test
```

Expected output:
```
Serial Diagnostics
Available ports: COM3 (USB-SERIAL CH340)
✓ Connected to COM3. Sending PING…
Result: Hardware acknowledged 'PING' with response: PONG.
```

### Supported commands (extend in `arduino_jarvis.ino`)

| JARVIS says | Arduino receives | Arduino responds |
|---|---|---|
| "Turn on the LED" | `LED_ON` | `ACK:LED_ON` |
| "Activate relay" | `RELAY_ON` | `ACK:RELAY_ON` |
| "Motor forward at half speed" | `MOTOR:FWD:127` | `ACK:MOTOR:FWD:127` |
| "Read the sensor" | `SENSOR_READ` | `SENSOR:512:2.50` |
| "Hardware status" | `STATUS` | `STATUS:LED=OFF:RELAY=OFF:...` |

---

## TTS Engine Configuration

JARVIS selects the best available voice engine automatically:

| Tier | Engine | Quality | Cost | Internet |
|---|---|---|---|---|
| 1 | ElevenLabs | ⭐⭐⭐⭐⭐ Cinematic | Paid (10k free) | Yes |
| 2 | edge-tts | ⭐⭐⭐⭐ Excellent | Free | Yes |
| 3 | pyttsx3 | ⭐⭐ Basic | Free | **No** |

### Recommended ElevenLabs voices for JARVIS

| Voice | ID | Style |
|---|---|---|
| Adam | `pNInz6obpgDQGcFmaJgB` | Deep, British, authoritative |
| Antoni | `ErXwobaYiN019PkySvjV` | Warm, composed |
| Josh | `TxGEqnHWrfWFTfGW9XjX` | Strong, clear |

Set `ELEVENLABS_VOICE_ID` in your `.env` to try different voices.

---

## Wake Word Engines

| Engine | Accuracy | Latency | Internet | Setup |
|---|---|---|---|---|
| **Porcupine** | ⭐⭐⭐⭐⭐ | Real-time | No | Needs access key + .ppn file |
| **Google STT** | ⭐⭐⭐⭐ | ~0.5s | Yes | Just set `WAKE_WORD_ENGINE=google` |
| **Sphinx** | ⭐⭐ | Low | No | `pip install pocketsphinx` |

### Setting up Porcupine (best accuracy)

1. Create a free account at https://console.picovoice.ai/
2. Copy your **Access Key** → `PORCUPINE_ACCESS_KEY` in `.env`
3. Go to **Porcupine** → **Train a model** → type "jarvis" → download the `.ppn` file
4. Set `PORCUPINE_KEYWORD_PATH=/absolute/path/to/jarvis_en_linux_v3.ppn` in `.env`

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                   Asyncio Event Loop                         │
│                                                              │
│  ┌──────────────┐   wake_word_detected   ┌────────────────┐ │
│  │   Listener   │ ─────────────────────→ │   (internal)   │ │
│  │  (bg thread) │                        │  record audio  │ │
│  │  Porcupine   │   command_received     │  + transcribe  │ │
│  │  or SR       │ ←───────────────────── │  (executor)    │ │
│  └──────────────┘                        └────────────────┘ │
│                              │                               │
│                    Events.COMMAND_RECEIVED                   │
│                              ↓                               │
│                      ┌──────────────┐                        │
│                      │    Brain     │                        │
│                      │  Claude API  │                        │
│                      │ action parse │                        │
│                      └──────────────┘                        │
│                       │           │                          │
│              ACTION_REQUEST    SPEAK                         │
│                       ↓           ↓                          │
│            ┌──────────────┐  ┌──────────────┐               │
│            │  Dispatcher  │  │ Synthesizer  │               │
│            │  → monitor   │  │ ElevenLabs   │               │
│            │  → launcher  │  │ edge-tts     │               │
│            │  → fetcher   │  │ pyttsx3      │               │
│            │  → serial    │  └──────────────┘               │
│            └──────────────┘                                  │
│                       │                                      │
│              ACTION_RESULT → Brain → SPEAK                   │
└─────────────────────────────────────────────────────────────┘
```

---

## Run Modes

```bash
# Full voice assistant (default)
python main.py

# Single text command — no microphone, great for testing
python main.py --text "What is the current CPU usage?"
python main.py --text "What's the weather in New York?"
python main.py --text "Open calculator"

# Hardware serial diagnostics
python main.py --serial-test

# TTS voice test
python main.py --tts-test

# Validate config and API keys
python main.py --check
```

---

## Troubleshooting

**"No module named 'pyaudio'"**
```bash
# Ubuntu/Debian
sudo apt install portaudio19-dev && pip install pyaudio
# macOS
brew install portaudio && pip install pyaudio
# Windows
pip install pipwin && pipwin install pyaudio
```

**"ANTHROPIC_API_KEY is not set"**  
Make sure you copied `.env.example` to `.env` and set your key.

**Wake word not detected**  
- Speak clearly and at normal volume
- Check your mic is not muted: `python -c "import speech_recognition as sr; r=sr.Recognizer(); m=sr.Microphone(); r.adjust_for_ambient_noise(m.__enter__()); print('Mic OK')"`
- Increase `energy_threshold` in `.env` if there's background noise
- Consider switching to Porcupine for the most reliable detection

**Serial port not found**
```bash
python main.py --serial-test
```
Check that `SERIAL_PORT` in `.env` matches the port shown in Device Manager / `ls /dev/tty*`.

**TTS no audio output**  
```bash
python main.py --tts-test
```
If pyttsx3 is being used and there is no sound, install espeak:
```bash
sudo apt install espeak    # Linux
```

---

## Extending JARVIS

### Adding a new voice command / action

1. **Add an action tag** to the system prompt in `brain/llm.py` (or let Claude infer it)
2. **Add a handler** in `actions/dispatcher.py`:
   ```python
   elif name == "my_new_action":
       result = await loop.run_in_executor(None, my_function, data.get("param"))
   ```
3. **Write the module function** in `actions/my_module.py`

### Adding a new Arduino command

1. Add a case to the `handleCommand()` function in `arduino_jarvis.ino`
2. Re-upload the sketch
3. Tell JARVIS: *"Send the command MY_COMMAND to the hardware"*

---

## License

MIT — build something incredible.
