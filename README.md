
# Pangolin Desktop
This project is licensed under the MIT License - see the LICENSE file for details.

Get a self contained release from the [`releases`](https://github.com/NerdCult/Pangolin-Desktop/releases)

A desktop chat interface for the [Pangolin AI Agentic library](https://github.com/your-org/pangolin-agent), built with [NiceGUI](https://nicegui.io/). Runs in your browser as a local web app, with support for multiple LLM providers, custom tools, skills, memory, guardrails, and text-to-speech.
<img width="957" height="881" alt="pangolin_desktop" src="https://github.com/user-attachments/assets/2c89bc20-d56d-402b-b1cd-55e5a416d1b7" />
## Requirements

- Python >= 3.12
- [`pangolin-app-core`](https://github.com/your-org/pangolin-app-core) 
- [`nicegui`](https://pypi.org/project/nicegui/) >= 1.4

## Installation

```bash
pip install pangolin-desktop
```

## Quick Start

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

The app opens at `http://127.0.0.1:8080` by default. Recommend using Chrome. 

## Custom App Manager (Recommended if you want to use custom components for API, Memory, Skills, Tools, or Guardrail)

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

    # API Keys can be registered in the start up script or in the UI. The UI does not manage the keys loaded in the launch script unless you overwrite the name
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
    app_manager=None,           # PangolinManager instance, or a default is created
    title='Pangolin Desktop',   # The tab Title in the browser
    storage_secret='any',       # Should be a strong password like value, this allows the app to store user/host specific settings like the TTS voice which is browser based not this app
    local_only=True,            # True -> 127.0.0.1, False -> 0.0.0.0
    reconnect_timeout=30,       # NiceGUI reconnect timeout in seconds
    port=8080,                  # Port to bind
    reload=False,               # False blocks ui.run from reloading on events like file writes and tool creations, True helps if you are actively working on the apps code
    **kwargs,                   # Passed through to nicegui.ui.run()
)
```

## Project Structure

```
Pangolin-Desktop/
├── README.md
├── pyproject.toml
├── examples/
│   └── 1_hello_pangolin_desktop.py   # Full example with custom AppManager
├── pangolin_desktop/
│   ├── __init__.py                   # Exports run_pangolin_desktop
│   ├── pd_view.py                    # Entry point; creates 
Utilities and Helpers
│   ├── utils/
│   │   ├── config_helper.py          # manage configs
│   │   ├── help_str.py               # text for help dialog
│   │   ├── key_helper.py             # help manage keys in ui
ChatView and runs NiceGUI
│   └── views/
│       ├── chat_view.py              # Main chat UI, message polling, guardrail dialogs
│       ├── settings_view.py          # Settings dialog
│       ├── add_key_dialog.py
│       ├── api_settings_form.py
│       ├── guardrail_settings_form.py
│       ├── memory_settings_form.py
│       ├── skills_settings_form.py
│       ├── toolbox_settings_form.py
│       ├── choices_dialog.py
│       ├── confirm_dialog.py
│       ├── inform_dialog.py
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
- **Text-to-speech** and speech-to-text and text-to-speech via browser APIs
- **Settings UI** for API, memory, skills, toolbox, and guardrail configuration
- **Custom component registration** through `PangolinManager`
- **Local-first** — stores data in `./db`, `./tools`, `./skills`, `./sessions` relative to your working directory

## Skills and Tools
The Pangolin Agent library has some basic tools built in and skills for how to develop your own components. Check the documentation there for how to copy those items.

[Copy Pangolin Agent built in skills and tools](https://github.com/NerdCult/Pangolin-Agent#:~:text=single%20user%20input.-,Built%2Din%20resources,-The%20built%2Din).

## Customization
### Add capabilities
As covered above one of the first ways you can customize Pangolin Desktop is by building and registering your own components (API, Memory, Skill manager, etc). You can also create your own tools and skills.

### Customize the UI/UX (post 0.2.200b1)
While you can completely rewrite this app as much as you like. To make simpler styling or behavior changes you can add a script.js and/or a style.css to the working directory and they will be appended to the app's built in style and script. Check the wiki for documentation on view element classes and ids. (This is still very much being updated. The target though is for every common component type to have a shared class and a unique class even if the built in style doens't use it, and each component should have a unique id)

You can put an icon.ico and a background.jpg in the working directory to change those elements and you can set the tab title with the title param in run_pangolin_desktop.

## License

See [LICENSE](LICENSE).
