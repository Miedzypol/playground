import sessionhandle as sh
import os, json
from config import openAIProviders
from click import prompt
from groq import Groq
from openai import OpenAI

client = None

PLACEHOLDER_API_KEY = "key"

class MissingAPIKeyError(Exception):
    pass

def getAPIKey(provider):
    with open("data/providers.json", "r") as file:
        keys = json.load(file)
    api_key = keys.get(provider, "")
    if not api_key or api_key == PLACEHOLDER_API_KEY:
        raise MissingAPIKeyError(
            f"No API key configured for {provider}. Add it in data/providers.json."
        )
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
    stream = Groq().chat.completions.create(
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



def describe_provider_error(error):
    if isinstance(error, MissingAPIKeyError):
        return str(error)
    if isinstance(error, NotImplementedError):
        return f"{error} Local models are disabled for now."
    if isinstance(error, FileNotFoundError):
        return "Missing configuration file. Run the app again to recreate data files."

    status = getattr(error, "status_code", None)
    if status in (401, 403):
        return "Authentication failed. Your API key is invalid, expired or lacks access."
    if status == 404:
        return "The model or endpoint was not found. Check the selected model name."
    if status == 429:
        return "Rate limit reached. Wait a moment and try again."
    if status is not None and status >= 500:
        return "The provider is unavailable right now. Try again in a few seconds."
    if status is not None:
        return f"The provider rejected the request (HTTP {status})."

    name = type(error).__name__
    if name in (
        "APIConnectionError",
        "APITimeoutError",
        "ConnectError",
        "ConnectTimeout",
        "ReadTimeout",
        "TimeoutException",
    ):
        return "Could not reach the provider. Check your connection and try again."

    return f"Request failed: {error}"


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

    try:
        providers[provider](prompt, chosenModel)
    except Exception as error:
        print()
        print(describe_provider_error(error))
        return 1

    return 0