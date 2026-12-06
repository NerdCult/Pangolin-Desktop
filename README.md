hello Pangolin Desktop

make this script run.py

```python
from nicegui import ui
from pangolin_desktop.views.chat_view import ChatView
from pangolin_desktop.app_managers.pangolin_manager import PangolinManager
from pangolin_desktop.registries.pangolin_key_registry import PangolinKeyRegistry

def run() -> None:
    app_manager = PangolinManager()
    _ = ChatView(app_manager)

    ui.run(native=True, title="Pangolin Desktop")

if __name__ in {"__main__", "__mp_main__"}:
    run()
```

then run with python run.py

requires pangolin_agent and running the skills and tools copy commands if you want them