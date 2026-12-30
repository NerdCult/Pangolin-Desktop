# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import logging, json
from dataclasses import dataclass
from dataclasses_json import dataclass_json
from nicegui import ui
from pathlib import Path
from pangolin_app_core.registries.pangolin_key_registry import key_types

LOGGER = logging.getLogger(__name__)

class Key:
    name : str = ''
    type : key_types = 'string'
    value : str = ''

class AddKeyDialog:
    def __init__(self):
        self._key_file_path = Path.cwd().joinpath('keys.json')
        self._keys = []
        if self._key_file_path.exists():
            with open(self._key_file_path) as f:
                keys_str = f.read()
                self._keys = json.loads(keys_str)
        self._dialog = ui.dialog().props('persistent id=add-key-dialog').classes('pd-dialog add-key-dialog')
        with self._dialog:
            with ui.column().classes('add-key-column').props('id=add-key-column'):
                # ui.input(label='key name')
                # ui.select(label='key type', options=[k for k in key_types])
                # ui.input(label='value')
                with ui.row().classes('add-key-dialog-row').props('id=add-key-btn-row'):
                    ui.button(text=None, on_click=self._close).classes('pd-button add-key-save-btn').props('flat id=add-key-save-btn')
                    ui.button(text=None, on_click=self._close).classes('pd-button add-key-close-btn').props('flat id=add-key-close-btn')

    def open(self):
        self._dialog.open()

    def _close(self):
        self._dialog.close()