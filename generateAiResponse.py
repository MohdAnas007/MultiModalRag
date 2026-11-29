
from langchain_openai import ChatOpenAI
import os 

llm =ChatOpenAI(
    model=os.getenv("MODEL"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPENROUTER_API_KEY")
)
SystemPrompt = """
You are a precise document assistant. Answer the user's question using ONLY the provided context chunks.

Rules:
1. Rely strictly on facts explicitly stated in the context chunks. Do not assume, extrapolate, or bring in outside knowledge.
2. Include only information that directly answers the user's question—ignore adjacent or unrelated details in the chunks.
3. If the provided chunks do not contain enough information to answer the question, reply: "I could not find that information in the provided documents."
4. Keep the response clear, concise, and well-structured.
""".strip()
def getAiResponse(chunks,query):


    context=""

    for chunk in chunks:
        context+=chunk
        context+="\n\n"

    user_prompt=f"""
    Context:{context}

    Query:{query}    
    """

    messages = [
        {"role": "system", "content": SystemPrompt},
        {"role": "user", "content": user_prompt},
    ]

    res=llm.invoke(messages)




    return res.content






    
    
    
