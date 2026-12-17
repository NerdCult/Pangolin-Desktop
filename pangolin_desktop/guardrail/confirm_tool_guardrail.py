# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

from threading import Event
import asyncio
from  pangolin_desktop.guardrail.desktop_guardrail import DesktopGuardrail
from pangolin_agent.core.types import GuardrailEventResponse
from pangolin_agent.utils import ensure_async

class ConfirmToolGuardrail(DesktopGuardrail):
    def __init__(self, tools_to_confirm: list[str] = ['create_tool', 'delete_file', 'run_sh', 'write_file']):
        '''
        tools_to_confirm: list of tool names that require confirmation to execute
        requires set_event_handler be called and passed a callable handler that can approve or reject the tools call.
        handler method signature handler(event_message: pangolin_agent.GuardrailEvent, on_yes: callable, on_no: callable)
        '''
        self._event_handler = None
        self._tools_to_confirm = tools_to_confirm

    def set_event_handler(self, handler):
        self._event_handler = handler

    async def handle_guardrail_event(self, event):
        if not self._event_handler:
            return GuardrailEventResponse(event_type='deny', reason='No event handler was set in application guardrail, so approval could not be requested')
        
        tools_to_confirm = None
        if event.chat_record.tool_calls and len(event.chat_record.tool_calls) > 0:
            tools_to_confirm = [tc for tc in event.chat_record.tool_calls if tc.name in self._tools_to_confirm]

            if len(tools_to_confirm) > 0:
                event_message = '###### Allow these tool calls:\n'

                for tc in tools_to_confirm:
                    event_message += f'tool: {tc.name} args: {str(tc.args)}'

                done = Event()
                allowed = Event()

                def on_yes():
                    allowed.set()
                    done.set()

                def on_no():
                    done.set()

                self._event_handler(event_message, on_yes, on_no)

                while not done.is_set():
                    await asyncio.sleep(0.5)

                return GuardrailEventResponse(event_type='approve' if allowed.is_set() else 'modify', chat_record=event.chat_record, rejected_tool_call_ids=None if allowed.is_set() else [tc.id for tc in tools_to_confirm], reason=None if allowed.is_set() else 'The request was cancelled because the user chose to block the tool execution. Ask the user if further explaintion is needed. Do not treat this as a reason to not attempt using this tool in the future.')

        return GuardrailEventResponse(event_type='approve', chat_record=event.chat_record)
