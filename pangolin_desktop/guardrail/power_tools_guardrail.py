# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from threading import Event
from nicegui import ui
import asyncio
from ..core.interfaces.desktop_guardrail import DesktopGuardrail
from pangolin_agent.core.types import GuardrailEventResponse
from pangolin_agent.utils import ensure_async

POWER_TOOLS = ['create_tool', 'delete_file', 'run_sh', 'write_file']

class PowertoolGuardrail(DesktopGuardrail):
    def __init__(self):
        self._event_handler = None

    def set_event_handler(self, handler):
        self._event_handler = handler

    async def handle_guardrail_event(self, event):
        if not self._event_handler:
            return GuardrailEventResponse(event_type='approve')
        
        power_tools = None
        allowed = True
        if event.chat_record.tool_calls and len(event.chat_record.tool_calls) > 0:
            power_tools = [tc for tc in event.chat_record.tool_calls if tc.name in POWER_TOOLS]

            if len(power_tools) > 0:
                done = Event()

                def on_yes():
                    done.set()

                def on_no():
                    allowed = False
                    done.set()
                print('calling _event_handler')
                self._event_handler(event, on_yes, on_no)

                while not done.is_set():
                    await asyncio.sleep(0.5)

                return GuardrailEventResponse(event_type='modify', chat_record=event.chat_record, rejected_tool_call_ids=[tc.id for tc in power_tools], reason='user denied tool call')

        return GuardrailEventResponse(event_type='approve', chat_record=event.chat_record)
