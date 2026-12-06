# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from nicegui import ui

class ConfirmDialog:
    '''
    helper dialog to confirm and action
    '''
    def __init__(self, message: str, on_yes: callable, on_no: callable):
        self._dialog = ui.dialog().props('persistent').style('background:#2d3748;color:#f9fafb;border-radius:0.5rem')
        self._on_yes = on_yes
        self._on_no = on_no
        with self._dialog:
            with ui.column():
                ui.markdown(message).classes('self-start text-white p-2 rounded-lg ')
                with ui.row().classes("w-full shrink-0 items-center gap-2 mt-2 h-auto min-h-0"):
                    ui.button(text='yes', on_click=self._yes)
                    ui.button(text='no', on_click=self._no)

    def _yes(self):
        try:
            self._on_yes()
            self._dialog.close()
        except Exception as e:
            ui.notification(e, color='red')

    def _no(self):
        try:
            self._on_no()
            self._dialog.close()
        except Exception as e:
            ui.notification(e, color='red')

    def open(self):
        self._dialog.open()
