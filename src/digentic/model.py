import os
from dotenv import load_dotenv
from google import genai

AI_MODEL = "gemini-3.5-flash"

load_dotenv()


def ask_model(prompt: str) -> str:
    api_key = os.environ["GEMINI_API_KEY"]
    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(model=AI_MODEL, contents=prompt)
    text = response.text
    if text is None:
        raise RuntimeError("Model returned no text")

    return text


if __name__ == "__main__":
    print(ask_model("In one sentence, what is an RSS feed?"))
