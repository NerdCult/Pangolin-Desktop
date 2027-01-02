# Copyright (c) 2026 Gene B. Denney. All Rights Reserved.

HELP_STR = """
### Pangolin Desktop Quick Guide
More Complete documentation at [Pangolin Desktop Wiki](https://github.com/NerdCult/Pangolin-Desktop/wiki)

Pangolin Desktop uses full session saves in order to facilitate the use of the Pangolin Agent library, which allows for the development of custom management for memory, skills, tools, and guardrails.

When you **Apply** a session config it will be saved as **\\_last\\_used** and the app will open directly to that session in subsequent use.

Alternatively, you can also **save as default** and the app will open directly to that session in subsequent use instead of **\\_last\\_used**.

1. Set a unique and informative session name
2. Select the API protocol you want to use
3. Set the URL to the LLM providor
4. Select the key to use. 'no key' is automatically registered to support local providers that just need a dummy key 
 or you can register your own keys. Values entered will be stored in .\\keys.json (use type `env var` or `file` to keep keys from being saved in that file)
5. The available models will load once a valid URL and key are set, select the model you want
6. Set the system prompt to set your agent's behavior
7. Set the max tokens (this is the size of the context kept in memory on the client side and sent to the api)
8. Set the max rounds (this controls how many tool call loops the agent can take for a single user prompt)
9. API Kwargs get passed through to the API handler and sent with each completion request 
    example for Anthropic: {'cache\\_control':{'type': 'ephemeral'}} or for OpenAI: {'reasoning\\_effort':'none'}. **WARNING** THIS CAN BREAK REQUESTS OR CAUSE UNEXPECTED BEHAVIOR
10. Set management for Memory, Skills, Toolbox, and Guardrails on the other tabs. Relative paths from the current working directory can be used (.\\db, .\\tools, etc)
11. **Save** the session for reuse
12. **Apply** the session to use the current showing configuration. 
"""    