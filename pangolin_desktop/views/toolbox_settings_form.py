# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui
from uuid import uuid1
from pangolin_app_core.core.interfaces.app_manager import AppManager
from pangolin_app_core.core.types.config import Config

class ToolboxSettingsForm():
    def __init__(self, app_manager: AppManager, config: Config, rebuild: callable):
        self._app_manager = app_manager
        self._config = config
        self._column = ui.column().classes('settings-column').props('id=toolbox-settings-column')

        with self._column:
    #### toolbox selection ####
            def toolbox_changed(value):
                self._config.toolbox_name = value.value
                rebuild()

            params, doc_str = self._app_manager.toolbox_init_args(self._config.toolbox_name)

            if self._config.toolbox_name not in self._app_manager.available_toolboxes():
                first = self._app_manager.available_toolboxes()[0]
                ui.notification(f'{self._config.toolbox_name} not in available toolboxes selecting {first}')
                self._config.toolbox_name = first

            ui.select(options=self._app_manager.available_toolboxes(), label='toolbox', value= self._config.toolbox_name, clearable=False).classes('param-input').on_value_change(toolbox_changed).tooltip(doc_str).props('id=toolbox-select')
            
    #### dynamically create inputs for params ####
            def update_args(name, value):
                self._config.toolbox_args[name] = value

            for param in params:
                name = param[0]
                if name not in self._config.toolbox_args.keys():
                    default = param[1] or ''
                    ann= param[2]
                    if not default or default == '':
                        if 'uuid' in str(ann):
                            default = str(uuid1())
                    if 'Path' in str(ann):
                        default = str(default)
                    self._config.toolbox_args[name] = default

                ui.input(label=param[0], value=self._config.toolbox_args[name] ).classes('param-input').on('keydown.enter', lambda e, n=name: update_args(n, e.sender.value)).on('blur',  lambda e, n=name: update_args(n, e.sender.value))

