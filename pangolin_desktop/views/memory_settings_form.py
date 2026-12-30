# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import logging
from nicegui import ui
from uuid import uuid4
from pangolin_app_core.app_managers.pangolin_manager import PangolinManager
from pangolin_app_core.core.types.config import Config
from .inform_dialog import InformDialog

LOGGER = logging.getLogger(__name__)

class MemorySettingsForm():
    def __init__(self, app_manager: PangolinManager, config: Config, rebuild: callable):
        self._app_manager = app_manager
        self._config = config
        self._column = ui.column().classes('settings-column memory-settings-column').props('id=memory-settings-column')

        with self._column:
            LOGGER.info('creating Memory Manager settings view')
    #### memory manager selection ####
            def memory_changed(value):
                LOGGER.info(f'{value.value} memory manager selected')
                self._config.memory_manager_name = value.value
                rebuild()

            params, doc_str = self._app_manager.memory_init_args(self._config.memory_manager_name)

            if self._config.memory_manager_name not in self._app_manager.available_memory_managers():
                first = self._app_manager.available_memory_managers()[0]
                ui.notification(f'{self._config.memory_manager_name} not in available memory managers selecting {first}', close_button=True)
                self._config.memory_manager_name = first
                
            ui.select(options=self._app_manager.available_memory_managers(), label='memory manager', value= self._config.memory_manager_name, clearable=False).classes('param-input memory-select').on_value_change(memory_changed).props('id=memory-select')

            inform_dialog = InformDialog('```\nSELECTED MANAGER INIT DOC STRING: \n' + doc_str + '\n```' if doc_str else '')
            ui.button(text=None, on_click=inform_dialog.open).props('flat id=memory-inform-btn').classes('pd-button memory-inform-btn')
            
    #### dynamically create inputs for params ####
            def update_args(name, value):
                self._config.memory_manager_args[name] = value

            LOGGER.debug(f'{len(params)} params found')
            for param in params:
                name = param[0]
                LOGGER.debug(f'param {name}')
                if name not in self._config.memory_manager_args.keys():
                    default = param[1]
                    ann= param[2]
                    if not default or default == '':
                        if 'uuid' in str(ann):
                            self._config.memory_manager_args[name] =str(uuid4())
                            continue
                    self._config.memory_manager_args[name] = default

                input = ui.input(label=name, value=self._config.memory_manager_args[name] ).classes('param-input').on('keydown.enter', lambda e, n=name: update_args(n, e.sender.value)).on('blur',  lambda e, n=name: update_args(n, e.sender.value))

                if 'uuid' in str(param[2]):
                    arg_key = name
                    uuid_input = input
                    def new_uuid():
                        new = str(uuid4())
                        self._config.memory_manager_args[arg_key] = new
                        uuid_input.value = new
                    ui.button(text=None, on_click=new_uuid).classes('pd-button new-uuid-btn').props('flat id=new-uuid-btn')
