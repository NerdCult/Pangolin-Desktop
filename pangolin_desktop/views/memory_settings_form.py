# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui
from uuid import uuid4
from ..core.interfaces.desktop_config import DesktopConfig

class MemorySettingsForm():
    def __init__(self, config: DesktopConfig, rebuild: callable):
        self.config = config
        self._column = ui.column().classes('w-full gap-2')

        with self._column:
            def memory_changed(value):
                self.config.memory_manager = value.value
                rebuild()

            ui.select(options=self.config.available_memory_managers, label='memory manager', value= self.config.memory_manager, clearable=False).classes('w-full').on_value_change(memory_changed)
         
            def update_args(name, value):
                self.config.memory_params[name] = value

            for param in self.config.selected_memory_init_args:
                name = param[0]
                if name not in self.config.memory_params.keys():
                    default = param[1]
                    ann= param[2]
                    if not default or default == '':
                        if 'uuid' in str(ann):
                            default = str(uuid4())
                    self.config.memory_params[name] = default

                ui.input(label=name, value=self.config.memory_params[name] ).classes('w-full').on('keydown.enter', lambda e, n=name: update_args(n, e.sender.value)).on('blur',  lambda e, n=name: update_args(n, e.sender.value))

