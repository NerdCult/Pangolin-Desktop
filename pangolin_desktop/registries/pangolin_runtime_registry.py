# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

import inspect
from pangolin_agent.core.interfaces import AgentRuntime
from pangolin_agent.core.exceptions import PangolinImportError
from ..core.interfaces.runtime_registry import RuntimeRegistry

class PangolinRuntimeRegistry(RuntimeRegistry):

    def __init__(self, load_pa_built_ins: bool = True):
        self.api_providers_registry = {}
        if load_pa_built_ins:
            try:
                from pangolin_agent.api_providers.open_ai_provider import OpenAIProvider, openai_agent_runtime
                self.register_provider('openai', OpenAIProvider, openai_agent_runtime)
            except PangolinImportError as e:
                print (e)
            try:
                from pangolin_agent.api_providers.anthropic_provider import AnthropicProvider, anthropic_agent_runtime
                self.register_provider('anthropic', AnthropicProvider, anthropic_agent_runtime)
            except PangolinImportError as e:
                print (e)
            try:
                from pangolin_agent.api_providers.gemini_provider import GeminiProvider, gemini_agent_runtime
                self.register_provider('gemini', GeminiProvider, gemini_agent_runtime)
            except PangolinImportError as e:
                print (e)

    def register_provider(self, api_name, provider_class, factory):
        '''
        adds a dict entry to self.api_providers_registry {api_name: {'constructor': provider, 'constructor_params': constructor_params, 'factory': runtime_factory, 'factory_params': factory_params}}
        params can be used to generate ui to set the values and see the defaults.
        '''
        init_sig = inspect.signature(provider_class.__init__)
        factory_sig = inspect.signature(factory)
        prov_init_params = []
        factory_params = []

        for name, param in init_sig.parameters.items():
            if name == 'self':
                continue
            default = (
                param.default if param.default is not inspect.Parameter.empty else None
            )
            prov_init_params.append((name,default))
        
        for name, param in factory_sig.parameters.items():
            if name == 'self':
                continue
            default = (
                param.default if param.default is not inspect.Parameter.empty else None
            )
            factory_params.append((name,default))

        self.api_providers_registry[api_name] = {
            'constructor': provider_class, 
            'constructor_params': prov_init_params,
            'factory': factory,
            'factory_params': factory_params}

    @property
    def available_apis(self):
        ''' the list of registered api options '''
        return [ a for a in self.api_providers_registry.keys()]

    def get_factory_args(self, api: str):
        ''' get the args for the specified api's runtime factory'''
        return self.api_providers_registry[api]['factory_params']

    def get_provider_args(self, api):
        ''' get the args for the specified api's provider'''
        return self.api_providers_registry[api]['constructor_params']

    def make_runtime( self, api, *args, **api_kwargs) -> AgentRuntime:
        ''' 
        set the runtime for the current session
        '''
        return self.api_providers_registry[api]['factory'](*args, **api_kwargs)
        
    def get_provider(self, api, *args):
        ''' creates an instance of the API Provider helper class that exposes a list_models() so a user can select from the available models'''
        return self.api_providers_registry[api]['constructor'](*args)
    