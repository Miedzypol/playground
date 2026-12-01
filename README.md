# (Epo) Playground
<img width="75" height="45" alt="playground" src="https://github.com/user-attachments/assets/6c54f686-e303-493c-8757-c2c85e470c5d" />

> **CLI for communicating with AI Agents**

Epo Playground is a command-line interface tool for interacting with AI models and systems, inspired by Pi and OpenCode CLI interfaces. Currently uses OpenRouter, Groq API and NanoGPT, with plans to add more providers and tools later.

## Notice
> Because the app is still in beta, we recommend to not use expensive AI models. Instead of fetching all models we use curated list of them that should be enough for most users. If it doesn't suite your needs, please edit config.py file in src/epo-playground. Thanks!

---

## Features

- **Interactive CLI** - Clean, colored interface with command support
- **Multiple AI Models** - Support for various models from OpenRouter
- **Streaming Responses** - Real-time response display
- **Session Management** - Start new sessions and clear chat history
- **System Prompts** - Configurable system prompts for different models
- **Auto-completion** - Intelligent command suggestions

---

## Installation

### Requirements
- Python 3.10 or higher
- pip (Python package manager)

### Quick Install

```bash
# Clone the repository
git clone https://github.com/Miedzypol/playground.git
cd playground

# Create virtual environment (optional but recommended)
python -m venv .venv

# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS/Linux
source .venv/bin/activate

# Install the project and its dependencies in editable mode
python -m pip install -e .

# Start the installed command
epo-playground
```

For a quick source checkout run, `python app.py` remains available.

---

## Configuration

### First run
On first launch, choose a provider and enter its API key when prompted. Provider keys, settings, and chat history are stored in the operating system's user data folder, not in the project directory. Keep that folder private.

### Optional Settings

Edit `config.ini` in the app's user data folder to change the default model. On Windows this is under `%LOCALAPPDATA%\Project Aurly\epo-playground`; settings and API keys are kept outside the project folder.

---

## Usage

### Running

```bash
epo-playground
```

### Available Commands

| Command | Description |
|---------|-------------|
| `/help` | Show help |
| `/clear` | Clear screen |
| `/exit` | Exit application |
| `/new` | Start new session (clear chat history) |
| `/model` | Change AI model |
| `/menu` | Open application menu |
| `/provider` | Add another AI provider |

### Basic Interaction

After launching, you can immediately ask questions:

```
>> Hello, how are you?

AI: Hello! I'm doing well, thank you for asking. How can I help you?

>> /model
# Opens interactive model selection

>> /new
Started new session.

>> /exit
Bye!
```

---

## Local Models

Local model inference is not currently implemented. Local models may appear in the selection flow, but selecting one will not work yet.

---

## Project Structure

```
playground/
├── app.py
├── pyproject.toml
├── requirements.txt
├── README.md
├── LICENSE
└── src/
    └── epo_playground/
        ├── __init__.py
        ├── ascii.py
        ├── cli.py
        ├── communication.py
        ├── config.ini
        ├── config.py
        └── data/
            └── *.json.example
```

---

## Testing a PyPI Release

The package can be built from the project root using [`pyproject.toml`](./pyproject.toml). Check that the name `epo-playground` is available on PyPI before choosing it for a public release.

Create a separate account at [TestPyPI](https://test.pypi.org/) and create an API token there. TestPyPI accounts and releases are separate from real PyPI.

Build and check the distributions from the project root:

```powershell
python -m pip install --upgrade build twine
python -m build
python -m twine check dist\*
```

Upload to TestPyPI. When prompted, use `__token__` as the username and your TestPyPI token as the password. Do not share or commit the token:

```powershell
python -m twine upload --repository testpypi dist\*
```

Install the uploaded package in a clean virtual environment and try it outside the repository:

```powershell
python -m venv .venv-test
.\.venv-test\Scripts\Activate.ps1
python -m pip install --index-url https://test.pypi.org/simple/ --extra-index-url https://pypi.org/simple/ epo-playground
epo-playground
```

The extra index lets pip download dependencies that are on PyPI rather than TestPyPI. After the TestPyPI install and startup checks pass, upload the same release distributions to PyPI:

```powershell
python -m twine upload dist\*
```

---

## config.ini Reference

### config.ini

```ini
[General]
version = 1.2
default_model = mistralai/mistral-nemo
```
---

## Contributing

Contributions are welcome! If you want to help:

1. Fork the repository
2. Create a new branch (`git checkout -b feature/name`)
3. Make changes and commit (`git commit -m 'Added new feature'`)
4. Submit a Pull Request

---

## License

The project is licensed under **BSD 3-Clause License**.

See [LICENSE](LICENSE) for details.

---
## What's in the next version?
### Next version: 1.4
Main features:
- Memory system
- Tool calling
Side features:
- Available to some users: new provider: Aurly Inference
- Custom OpenAI provider

--
## Author

**Project Aurly** (ayllo)

---

## Contact

For questions or issues, open an Issue in the GitHub repository.

---

*Epo Playground v1.3.1 | (c) 2026 Project Aurly*
<img width="2400" height="2400" alt="wallpaper" src="https://github.com/user-attachments/assets/b3ed1df2-4015-4e28-be79-f07186fb8518" />
