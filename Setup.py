#!/usr/bin/env python3
"""
One-command setup for Personal MCP Server.
Works on Windows, macOS, and Linux.

Usage:
    python setup.py
"""
 
import os
import shlex
import shutil
import subprocess
import sys


def run(cmd: list[str]) -> None:
    print(f"-> Running: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)


def user_allows_model_download(model: str) -> bool:
    explicit_choice = os.environ.get("OLLAMA_PULL_MODEL")
    if explicit_choice is not None:
        return explicit_choice.strip().lower() in {"1", "yes", "y", "true"}

    try:
        answer = input(
            f"Download Ollama model '{model}' now? "
            "This can use several GB and take time. [y/N]: "
        )
    except EOFError:
        return False
    return answer.strip().lower() in {"y", "yes"}


def main() -> None:
    print("== Personal MCP Server setup ==")

    # 1. Python dependencies
    print("-> Installing Python dependencies...")
    run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

    # 2. Backend configuration
    has_online_key = bool(os.environ.get("ONLINE_API_KEY") or os.environ.get("GEMINI_API_KEY"))
    offline_type = os.environ.get("OFFLINE_BACKEND_TYPE", "openai").strip().lower()
    offline_configured = False

    if offline_type == "none":
        print("-> Offline fallback disabled.")
    elif offline_type == "custom":
        custom_command = os.environ.get("OFFLINE_CUSTOM_CMD")
        if custom_command:
            try:
                argv = shlex.split(custom_command, posix=(os.name != "nt"))
                executable_available = bool(argv) and shutil.which(argv[0]) is not None
            except ValueError:
                executable_available = False
            if executable_available:
                print(f"-> Custom offline backend found: {custom_command}")
                offline_configured = True
            else:
                print(f"-> Custom command is not executable yet: {custom_command}")
        else:
            print(
                "-> OFFLINE_BACKEND_TYPE=custom requires OFFLINE_CUSTOM_CMD.\n"
                "   Set it to a command that reads a prompt from stdin."
            )
    elif offline_type == "openai":
        base_url = os.environ.get("OFFLINE_BASE_URL", "http://localhost:11434/v1")
        model = os.environ.get("OFFLINE_MODEL", os.environ.get("OLLAMA_MODEL", "llama3:8b"))
        print(
            "-> Optional OpenAI-compatible offline fallback selected.\n"
            f"   Endpoint: {base_url}\n"
            f"   Model: {model}\n"
            "   Ollama is optional. The model is not downloaded unless you approve it."
        )
        if shutil.which("ollama") is not None:
            offline_configured = True
            if user_allows_model_download(model):
                print(f"-> Pulling Ollama model: {model}")
                run(["ollama", "pull", model])
        elif os.environ.get("OFFLINE_BASE_URL"):
            offline_configured = True
        else:
            print("-> Ollama not found on PATH; offline fallback is optional and not active.")
    else:
        print("-> OFFLINE_BACKEND_TYPE must be 'openai', 'custom', or 'none'.")

    # 3. Online key status
    if not has_online_key:
        print("-> No ONLINE_API_KEY or GEMINI_API_KEY set; online AI is disabled.")
    else:
        print("-> Online API key detected — online path enabled.")

    if not has_online_key and not offline_configured:
        print("-> No usable backend is configured yet.")

    print("== Setup complete. Run: python personal_MCP_server.py ==")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as e:
        print(f"Setup step failed: {e}")
        sys.exit(1)
