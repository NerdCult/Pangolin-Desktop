# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui
from uuid import uuid1
from ..core.interfaces.desktop_config import DesktopConfig

class SkillsSettingsForm():
    def __init__(self, config: DesktopConfig, rebuild: callable):
        self.config = config
        self._column = ui.column().classes('w-full gap-2')

        with self._column:
            def memory_changed(value):
                self.config.skills_manager = value.value
                rebuild()

            ui.select(options=self.config.available_skills_managers, label='skill manager', value= self.config.skills_manager, clearable=False).classes('w-full').on_value_change(memory_changed)
         
            def update_args(name, value):
                self.config.skills_params[name] = value

            for param in self.config.selected_skills_init_args:
                pass
                name = param[0]
                if name not in self.config.skills_params.keys():
                    default = param[1] or ''
                    ann= param[2]
                    if not default or default == '':
                        if 'uuid' in str(ann):
                            default = str(uuid1())
                    if 'Path' in str(ann):
                        default = str(default)
                    self.config.skills_params[name] = default

                ui.input(label=param[0], value=self.config.skills_params[name] ).classes('w-full').on('keydown.enter', lambda e: update_args(name, e.sender.value)).on('blur',  lambda e: update_args(name, e.sender.value))

