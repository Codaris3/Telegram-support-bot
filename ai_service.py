import os
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

#connecting to Groq (It works through API OpenAI)
client = AsyncOpenAI(
    api_key=os.getenv("AI_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

async def get_ai_reply(problem_text: str)-> str:
    """Send text of the problem to AI, and back the answer"""
    try:
        response = await client.chat.completions.create(
            model="openai/gpt-oss-20b", #Free and fast model
            messages=[
                {"role": "system", "content": "You are a helpful customer support agent. Reply to the user's problem politely and briefly."},
                {"role": "user", "content": problem_text}
            ],
            max_tokens=150
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"AI Error: {e}")
        return "Sorry, I am having trouble thinking right now"
