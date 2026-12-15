"""Launch locally with a hidden prompt. No key is written to disk."""
import getpass
import os
import sys

if not os.getenv("OPENAI_API_KEY"):
    os.environ["OPENAI_API_KEY"] = getpass.getpass("OpenAI API key (hidden, Enter for offline): ").strip()
os.execv(sys.executable, [sys.executable, "-m", "streamlit", "run", "app.py",
                          "--server.address", "localhost", "--browser.gatherUsageStats", "false"])
