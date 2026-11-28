import json

from groq import Groq
from openai import OpenAI

from . import sessionhandle as sh
from .config import openAIProviders
from .paths import PROVIDERS_FILE

client = None

def getAPIKey(provider):
    with open(PROVIDERS_FILE, "r", encoding="utf-8") as file:
        keys = json.load(file)
    api_key = keys[provider]
    return api_key

def openAIclient(provider):
    global client
    client = OpenAI(
        base_url=openAIProviders[provider],
        api_key=getAPIKey(provider),
    )
    return client

def requestOpenAI(prompt, model="mistralai/mistral-nemo"):
    sh.addmessage("user", prompt)
    stream = client.chat.completions.create(
        model=model,
        messages=sh.messages,
        stream=True,
    )
    full = ""
    print("\nAI: ", end="", flush=True)
    is_first = True
    for chunk in stream:
        text = chunk.choices[0].delta.content
        if text:
            text = text.replace("\\n", "\n")
            if is_first:
                text = text.lstrip("\n")
                is_first = False
            print(text, end="", flush=True)
            full += text
    print()
    sh.addmessage("assistant", full)
    return 0

def requestOpenRouter(prompt, model="mistralai/mistral-nemo"):
    openAIclient('openrouter')
    requestOpenAI(prompt, model)
    return 0

def requestNanoGPT(prompt, model="upstage/solar-mini-4-5"):
    openAIclient('nanogpt')
    requestOpenAI(prompt, model)
    return 0



def requestGroq(prompt, model="llama-3.3-70b-versatile"):
    sh.addmessage("user", prompt)
    options = {}
    if model.startswith("openai/gpt-oss-"):
        options["reasoning_effort"] = "medium"
    stream = Groq(api_key=getAPIKey("groq")).chat.completions.create(
        model=model,
        messages=sh.messages,
        stream=True,
        **options,
    )
    full = ""
    print("\nAI: ", end="", flush=True)
    is_first = True
    for chunk in stream:
        text = chunk.choices[0].delta.content
        if text:
            text = text.replace("\\n", "\n")
            if is_first:
                text = text.lstrip("\n")
                is_first = False
            print(text, end="", flush=True)
            full += text
    print()
    sh.addmessage("assistant", full)
    return 0

    
def requestLocalModel(prompt, model):
    raise NotImplementedError("Local model request function is not implemented yet.")



def requestAPI(prompt, chosenModel, availableModels, provider=None):
    providers = {
        "local": requestLocalModel,
        "openrouter": requestOpenRouter,
        "groq": requestGroq,
        "nanogpt": requestNanoGPT,
    }

    

    

    if provider is None:
        provider = next(
            (
                name for name, models in availableModels.items()
                if chosenModel in models
            ),
            None
        )

    if provider not in providers:
        raise ValueError(f"Unknown model provider: {provider}")

    providers[provider](prompt, chosenModel)

    return 0