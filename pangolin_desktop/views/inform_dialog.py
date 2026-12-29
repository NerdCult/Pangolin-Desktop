# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import logging
from nicegui import ui

LOGGER = logging.getLogger(__name__)

class InformDialog:
    def __init__(self, message : str):
        self._dialog = ui.dialog().props('persistent id=inform-dialog').classes('pd-dialog inform-dialog')
        with self._dialog:
            with ui.column().classes('inform-column').props('id=inform-column'):
                ui.markdown(message).classes('pd-markdown inform-markdown').props('id=inform-msg-markdown')
                with ui.row().classes('inform-dialog-row').props('id=inform-btn-row'):
                    ui.button(text=None, on_click=self._close).classes('pd-button inform-close-btn').props('flat id=inform-close-btn')

    def open(self):
        self._dialog.open()

    def _close(self):
        self._dialog.close()