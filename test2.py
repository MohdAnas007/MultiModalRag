from langchain_openai import ChatOpenAI
import os
import base64
from dotenv import load_dotenv
load_dotenv()


llm = ChatOpenAI(
    model=os.getenv("MODEL"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPENROUTER_API_KEY")
)

# Read image
with open("./images/image_0.png", "rb") as f:
    image_bytes = f.read()

# Convert to Base64
image_b64 = base64.b64encode(image_bytes).decode("utf-8")

# Send image to LLM
messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "text",
                "text": "Describe this image in detail. Explain its diagrams, charts, labels and text."
            },
            {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/png;base64,{image_b64}",
                    "detail": "high"
                }
            }
        ]
    }
]

response = llm.invoke(messages)

print(response.content)