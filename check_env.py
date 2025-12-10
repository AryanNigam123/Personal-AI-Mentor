import os
from dotenv import load_dotenv, dotenv_values

print("Current folder:", os.getcwd())

# Show everything python-dotenv sees
print("dotenv_values():", dotenv_values())

# Load into environment
load_dotenv()

# Show what OPENAI_API_KEY is
print("OPENAI_API_KEY from os.getenv():", repr(os.getenv("OPENAI_API_KEY")))
