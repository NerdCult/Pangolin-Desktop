# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui

class ConfirmDialog:
    '''
    helper dialog to confirm and action
    '''
    def __init__(self, message: str, on_yes: callable, on_no: callable):
        self._dialog = ui.dialog().props('persistent').classes('pd-dialog')
        self._on_yes = on_yes
        self._on_no = on_no
        with self._dialog:
            with ui.column():
                ui.markdown(message).classes('pd-markdown confirm-markdown')
                with ui.row().classes('confirm-dialog-row'):
                    ui.button(text=None, on_click=self._yes).classes('pd-button yes-button').props('flat')
                    ui.button(text=None, on_click=self._no).classes('pd-button no-button').props('flat')

    def _yes(self):
        try:
            self._dialog.close()
            self._on_yes()
        except Exception as e:
            ui.notification(e, color='red')

    def _no(self):
        try:
            self._dialog.close()
            self._on_no()
        except Exception as e:
            ui.notification(e, color='red')

    def open(self):
        self._dialog.open()
