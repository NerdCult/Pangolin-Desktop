# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import logging
from nicegui import ui
from uuid import uuid1
from pangolin_app_core.app_managers.pangolin_manager import PangolinManager
from pangolin_app_core.core.types.config import Config
from .inform_dialog import InformDialog

LOGGER = logging.getLogger(__name__)

class ToolboxSettingsForm():
    def __init__(self, app_manager: PangolinManager, config: Config, rebuild: callable):
        self._app_manager = app_manager
        self._config = config
        self._column = ui.column().classes('settings-column toolbox-settings-column').props('id=toolbox-settings-column')

        with self._column:
            LOGGER.info('creating Toolbox settings view')
    #### toolbox selection ####
            def toolbox_changed(value):
                LOGGER.info(f'{value.value} toolbox selected')
                self._config.toolbox_name = value.value
                rebuild()

            params, doc_str = self._app_manager.toolbox_init_args(self._config.toolbox_name)

            if self._config.toolbox_name not in self._app_manager.available_toolboxes():
                first = self._app_manager.available_toolboxes()[0]
                ui.notification(f'{self._config.toolbox_name} not in available toolboxes selecting {first}', close_button=True)
                self._config.toolbox_name = first

            ui.select(options=self._app_manager.available_toolboxes(), label='toolbox', value= self._config.toolbox_name, clearable=False).classes('param-input toolbox-select').on_value_change(toolbox_changed).props('id=toolbox-select')
            
            inform_dialog = InformDialog('```\nSELECTED MANAGER INIT DOC STRING: \n' + doc_str + '\n```' if doc_str else '')
            ui.button(text=None, on_click=inform_dialog.open).props('flat id=toolbox-inform-btn').classes('pd-button toolbox-inform-btn')
            
    #### dynamically create inputs for params ####
            def update_args(name, value):
                LOGGER.debug(f'updating toolbox arg {name} {value}')
                self._config.toolbox_args[name] = value


            LOGGER.debug(f'{len(params)} params found')
            for param in params:
                name = param[0]
                LOGGER.debug(f'param {name}')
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

