
from langchain_openai import ChatOpenAI
import os 
from utils.prompts import SystemPrompt
llm =ChatOpenAI(
    model=os.getenv("MODEL"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPENROUTER_API_KEY")
)


def getAiResponse(chunks,query,list_of_imageB64):


    context=""

    for chunk in chunks:
        context+=chunk
        context+="\n\n"

    content = [
        {
            "type": "text",
            "text": f"""
            Context:
            {context}

            Query:
            {query}
            """
        }
    ]

    for img in list_of_imageB64:
        content.append({
            "type": "image_url",
            "image_url": {
                "url": f"data:image/png;base64,{img}"
            }
        })  


    messages = [
        {"role": "system", "content": SystemPrompt},
        {"role": "user", "content": content}
    ]


    res=llm.invoke(messages)


    return res.content






    
    
    
