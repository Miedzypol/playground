import datetime
import json
from prompt_toolkit.styles import Style

from .paths import MODELS_DIR, SAVE_FILE, initialize_user_files

initialize_user_files()

LOCAL_MODELS_DIR = MODELS_DIR
LOCAL_MODELS_REGISTRY = {}

startupMessage = '='*50+"""
Hi,
We currently use curated list of cheap AI models.
We could let you use more expensive models but you couldn't use them at their full potential here.
If you still want to use them, please edit config.py, list called 'availableModels'. 
Thanks!
"""+'='*50

# list(availableModels.keys())

openAIProviders = {
    "openrouter": "https://openrouter.ai/api/v1",
    "nanogpt": "https://api.nano-gpt.com/api/v1"
}

MENU_STYLE = Style.from_dict({
    'dialog': 'bg:#0f120f',
    'dialog.body': 'bg:#1a1f1a #d8ded6',
    'dialog shadow': 'bg:#050605',
    'frame.border': '#7ccf6b',
    'frame.label': '#f2d45c bold',
    'radio': '#d8ded6',
    'radio-checked': '#7ccf6b bold',
    'radio-selected': '#f2d45c',
    'button': 'bg:#1a1f1a #d8ded6',
    'button.focused': 'bg:#f2d45c #0f120f bold',
})


def _load_save():
    with open(SAVE_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


save = _load_save()

availableModels = {
    "openrouter": [
        "mistralai/mistral-nemo",
        "recursive/flint-v1.0:free",
        "poolside/laguna-s-2.1:free",
        "mistralai/mistral-nemo",
        "inclusionai/ling-3.0-flash",
        "openai/gpt-oss-120b"
    ],

    "groq": [
        "openai/gpt-oss-120b",
        "openai/gpt-oss-20b",
        "qwen/qwen3.8-27b"
    ],
    "nanogpt": [
        "upstage/solar-mini-4-5",
        "google/gemma-4-26b-a4b-it",
        "tencent/hy4-flash",
        "z-ai/glm-5.3-flash"
    ],
    "local": []
}


def _refresh_model_state():
    global chosenModel, enabled_providers, enabled_models, model_name
    chosenModel = save.get("selectedModel") or save.get("defaultModel", "")
    enabled_providers = save.get("enabledProviders", [])
    enabled_models = [
        model
        for provider, models in availableModels.items()
        if provider == "local" or provider in enabled_providers
        for model in models
    ]
    if chosenModel not in enabled_models:
        chosenModel = enabled_models[0] if enabled_models else ""
    model_name = chosenModel.split("/")[-1].replace("-", " ") if chosenModel else "assistant"


def _build_system_prompt():
    return f"""You are {model_name}, a helper AI in the Epo Playground app.
    Respond to user in a nice, polite way, listen to it. You cannot commit anything illegal.
    Never use emojis or emoticons. Do not output Unicode emoji characters, ASCII emoticons, or emoji shortcodes such as :smile:.
    Use plain ASCII characters only. Do not use Unicode punctuation or typographic variants such as the non-breaking hyphen (U+2011); use standard ASCII punctuation instead.
    If user meows, meow to it back.

    Basic information:
    - Epo Playground is made by Project Aurly
    - Current date and time: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

    Markdown formatting DOES NOT WORK in this app. Do not use it. Do not use any formatting, just plain text.
    If any of these fields are empty, it means that they weren't filled out by user.
    User's name: {save.get('username', 'User')}
    Their country: {save.get('country', '')} (Their country doesn't exactly mean the language you should communicate in with them)
    Their pronouns: {save.get('pronouns', '')}

    User prompt:
    """


def _refresh_prompt():
    global _base_system_prompt, systemPrompt
    _base_system_prompt = _build_system_prompt()
    systemPrompt = _base_system_prompt


def reload_save():
    updated = _load_save()
    save.clear()
    save.update(updated)
    _refresh_model_state()
    _refresh_prompt()


_refresh_model_state()
_refresh_prompt()
