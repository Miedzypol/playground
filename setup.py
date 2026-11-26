import utils, os, json, shutil
from config import MENU_STYLE
from rich.console import Console
from rich.panel import Panel
console = Console()



with open("data/save.json", "r") as file:
    save = json.load(file)


from prompt_toolkit.shortcuts import radiolist_dialog 

# console.print(Panel("content",title="title",border_style="green",))

def addprovider():
    providers = [
        ("openrouter", "OpenRouter"),
        ("groq", "Groq"),
        ("nanogpt", "NanoGPT"),
    ]
    with open("data/providers.json", "r") as file:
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
        with open("data/providers.json", "w") as file:
            json.dump(prov, file)
        
        if choice == "openrouter":
            prov["openrouter"] = apiKey
        elif choice == "nanogpt":
            prov["nanogpt"] = apiKey
        
        
    else:
        print("If you want to provide it later, change it in data/providers.json")
    dump_save()
    with open("data/providers.json", "w") as file:
        json.dump(prov, file)


def dump_save():
    with open("data/save.json", "w") as file:
        json.dump(save, file)

def introduction():
    print('setup.py booted')
    os.system("cls" if os.name == "nt" else "clear")
    console.print(Panel("Please wait, we are currently initializing your environment.",title="Initializing...",border_style="red",))
    filesToCopy = [
        "data/save.json",
        "data/providers.json",
        "data/sessions.json",
        ".env"
    ]
    for item in filesToCopy:
        shutil.copyfile(item+".example", item)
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

    console.print(Panel(f"All set up, {save['username']}! Welcome to the Playground!",title="Welcome!",border_style="green",))
    save['firstTime'] = False
    input(f"\n\nPress enter to continue...")
    dump_save()

