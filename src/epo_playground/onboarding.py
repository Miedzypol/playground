import json
import os

from rich.console import Console
from rich.panel import Panel

from .config import MENU_STYLE
from .paths import PROVIDERS_FILE, SAVE_FILE, initialize_user_files

console = Console()


initialize_user_files()

with open(SAVE_FILE, "r", encoding="utf-8") as file:
    save = json.load(file)


from prompt_toolkit.shortcuts import radiolist_dialog 

# console.print(Panel("content",title="title",border_style="green",))

def addprovider():
    providers = [
        ("openrouter", "OpenRouter"),
        ("groq", "Groq"),
        ("nanogpt", "NanoGPT"),
    ]
    with open(PROVIDERS_FILE, "r", encoding="utf-8") as file:
        prov = json.load(file)

    enabled = save['enabledProviders']

    available = [
        provider for provider in providers
        if provider[0] not in enabled
    ]

    if not available:
        print("All providers are already enabled.")
        return

    choice = radiolist_dialog(
        title="Provider Selection",
        text="Select the provider you'd like to use.",
        values=available,
        style=MENU_STYLE,
        ok_text="Select",
    ).run()

    if choice is None:
        return

    enabled.append(choice)

    provideKeyNow = input("Would you like to provide API key now? [Y/N]: ").strip().lower()
    if provideKeyNow == "y":
        apiKey = input(f"Input {choice.upper()} API key: ")
        
        
        prov[choice] = apiKey
        with open(PROVIDERS_FILE, "w", encoding="utf-8") as file:
            json.dump(prov, file)
        
        
    else:
        print(f"If you want to provide it later, change it in {PROVIDERS_FILE}")
    dump_save()
    with open(PROVIDERS_FILE, "w", encoding="utf-8") as file:
        json.dump(prov, file)


def dump_save():
    with open(SAVE_FILE, "w", encoding="utf-8") as file:
        json.dump(save, file)

def introduction():
    initialize_user_files()
    print('setup.py booted')
    os.system("cls" if os.name == "nt" else "clear")
    console.print(Panel("Please wait, we are currently initializing your environment.",title="Initializing...",border_style="red",))
    console.print(Panel("We do not store your information or sessions in the cloud. Everything is locally stored on your computer.",title="Notice",border_style="red",))
    console.print(Panel("Welcome to the Playground! Let's get started. Press enter to continue.",title="",border_style="green",))
    input()
    console.print(Panel("To get you started, you need to select a provider. Do you want to do it now?",title="Providers",border_style="green",))
    option = input("Y/N: ").strip().lower()

    if option=='y':addprovider()

    print(f"\nIf you want to add another provider later, use /provider command in the app.")
    input(f"\n\nPress enter to continue...")
    os.system("cls" if os.name == "nt" else "clear")
    console.print(Panel("Hello, u-uhh... what was your username?",title="User Information",border_style="green",))
    save['username'] = input("Username: ")

    console.print(Panel(f"Hmmm.... interesting, {save['username']}. How should I refer to you?",title="User Information",border_style="green",))
    save['pronouns'] = input("Pronouns: ")

    console.print(Panel("Alright, last thing. Can I know where are your from? This will help us later in our conversations.",title="User Information",border_style="green",))
    save['country'] = input("Country: ")

    console.print(Panel(f"All set up, {save['username']}! Welcome to the Playground!",title="Welcome!",border_style="green",))
    save['firstTime'] = False
    input(f"\n\nPress enter to continue...")
    dump_save()

