import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": "You are a friendly AI mentor."},
        {"role": "user", "content": "Give me 2 tips to learn GenAI faster."}
    ]
)

print(response.choices[0].message.content)
