HELP_STR = """
Pangolin Desktop uses full session saves in order to facilitate the use of the Pangolin Agent library, which allows for the development of custom management for memory, skills, tools, and guardrails.
When you *Apply* a session config it will be saved as the *Last Used* which will be the session that shows in the settings window when you open the app in subsequent use.
You can also save a session as *default* and the app will open directly to that session in subsequent use.

1. Set a unique and informative session name
2. Select the API protocol you want to use
3. Set the URL to the LLM providor
4. Select the key to use. 'no key' is automatically registered to support local providers that just need a dummy key 
 or you can register your own keys in your Pangolin Desktop launch script:

```python 
# Register API keys (string, env var, or file):                                     
app_manager.key_registry.register_key('openai', 'string', 'sk-...')               
app_manager.key_registry.register_key('anthropic', 'env_var', 'ANTHROPIC_API_KEY')
app_manager.key_registry.register_key('gemini', 'file', './gemini.key')       
```
5. The available models will load once a valid URL and key are set, select the model you want
6. Set the system prompt to set your agent's behavior
7. Set the max tokens (this is the size of the context kept in memory on the client side)
8. Set the max rounds (this controls how many tool call loops the agent can take for a single user prompt)
9. API Kwargs is passed through to the API handler and sent with each completion request 
    example for Anthropic: {'cache_control':{'type': 'ephemeral'}}
10. Set management for Memory, Skills, Toolbox, and Guardrails on the other tabs
11. *Save* the session for reuse, using the load button
12. *Apply* the session to use the current showing configuration. 
"""    