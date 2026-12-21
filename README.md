
# Pangolin Desktop

A desktop chat interface for the [Pangolin AI Agentic library](https://github.com/your-org/pangolin-agent), built with [NiceGUI](https://nicegui.io/). Runs in your browser as a local web app, with support for multiple LLM providers, custom tools, skills, memory, guardrails, and text-to-speech.
<img width="957" height="881" alt="pangolin_desktop" src="https://github.com/user-attachments/assets/2c89bc20-d56d-402b-b1cd-55e5a416d1b7" />
## Requirements

- Python >= 3.14
- [`pangolin-app-core`](https://github.com/your-org/pangolin-app-core) 
- [`nicegui`](https://pypi.org/project/nicegui/) >= 1.4

## Installation

```bash
# Clone this repo and the pangolin-app-core repo
git clone https://github.com/your-org/Pangolin-Desktop.git
cd Pangolin-Desktop

# Install in editable mode (so you can hack on it)
pip install -e .

# Install pangolin-app-core from its repo as well
pip install -e ../pangolin-app-core  # or however you have it laid out
```

## Quick Start

Create a `run.py` next to the `pangolin_desktop` package:

```python
import os
from pathlib import Path
from pangolin_desktop.pd_view import run_pangolin_desktop

if __name__ in {"__main__", "__mp_main__"}:
    # Pangolin Desktop creates support folders (./tools, ./skills, ./db, etc.)
    # relative to the current working directory, so launch from the folder
    # where you want those to live.
    os.chdir(Path(__file__).parent)
    run_pangolin_desktop()
```

Then run:

```bash
python run.py
```

The app opens at `http://127.0.0.1:8080` by default.

## Custom App Manager (Recommended for Real Use)

If you want to register your own providers, memory managers, skills, toolboxes, or guardrails, use `PangolinManager`:

```python
# run.py
import logging
import os
from pathlib import Path

from pangolin_app_core.app_managers.pangolin_manager import PangolinManager
from pangolin_desktop.pd_view import run_pangolin_desktop

logging.basicConfig(
    filename='pangolin.log',
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    filemode='w',
)

# Keep logging alive across NiceGUI shutdown
logging.shutdown = lambda *args, **kwargs: None

def run() -> None:
    app_manager = PangolinManager()

    # Register your own Pangolin Agent components:
    # app_manager.runtime_registry.register_provider('my-api', MyProvider, MyFactory)
    # app_manager.memory_registry.register_manager('my-memory', MyMemoryManager)
    # app_manager.skills_registry.register_manager('my-skills', MySkillManager)
    # app_manager.toolbox_registry.register_manager('my-toolbox', MyToolbox)
    # app_manager.guardrail_registry.register_manager('my-guardrail', MyGuardrail)

    # Register API keys (string, env var, or file):
    # app_manager.key_registry.register_key('openai', 'string', 'sk-...')
    # app_manager.key_registry.register_key('anthropic', 'env_var', 'ANTHROPIC_API_KEY')
    # app_manager.key_registry.register_key('gemini', 'file', './gemini.key')

    run_pangolin_desktop(app_manager=app_manager)

if __name__ in {"__main__", "__mp_main__"}:
    os.chdir(Path(__file__).parent)
    run()
```

See `examples/1_hello_pangolin_desktop.py` for a fully commented example.

## `run_pangolin_desktop` Options

```python
run_pangolin_desktop(
    app_manager=None,      # PangolinManager instance, or a default is created
    local_only=True,       # True -> 127.0.0.1, False -> 0.0.0.0
    reconnect_timeout=30,  # NiceGUI reconnect timeout in seconds
    port=8080,             # Port to bind
    **kwargs,              # Passed through to nicegui.ui.run()
)
```

Useful `kwargs` pass-throughs include `native` (desktop mode), `auto_open_browser`, `host`, etc. See the NiceGUI docs for the full list.

## Project Structure

```
Pangolin-Desktop/
├── README.md
├── pyproject.toml
├── examples/
│   └── 1_hello_pangolin_desktop.py   # Full example with custom AppManager
├── pangolin_desktop/
│   ├── __init__.py                   # Exports run_pangolin_desktop
│   ├── pd_view.py                    # Entry point; creates ChatView and runs NiceGUI
│   └── views/
│       ├── chat_view.py              # Main chat UI, message polling, guardrail dialogs
│       ├── settings_view.py          # Settings dialog
│       ├── api_settings_form.py
│       ├── guardrail_settings_form.py
│       ├── memory_settings_form.py
│       ├── skills_settings_form.py
│       ├── toolbox_settings_form.py
│       ├── choices_dialog.py
│       ├── confirm_dialog.py
│       ├── nicegui_view.py
│       ├── pangolin_view.py
│       ├── script.js                 # Client-side TTS/STT helpers
│       ├── style.css
│       ├── background.jpg
│       └── icon.ico
```

## Features

- **Chat interface** with streaming assistant replies, thinking blocks, and tool-call expansions
- **File uploads** (images) with thumbnail previews
- **Text-to-speech** and speech-to-text via browser APIs
- **Settings UI** for API, memory, skills, toolbox, and guardrail configuration
- **Custom component registration** through `PangolinManager`
- **Local-first** — stores data in `./db`, `./tools`, `./skills` relative to your working directory

## Developing

This is a beta (`0.1.0b1`) and tracks the repo versions of `pangolin-app-core` and `pangolin-agent`. Expect breaking changes as the underlying libraries stabilize.

To contribute, fork the repo, make your changes, and submit a PR. Please keep the snark to a minimum.

## License

See [LICENSE](LICENSE).
