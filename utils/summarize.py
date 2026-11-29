import json
from langchain_openai import ChatOpenAI
from langchain_ollama.chat_models import ChatOllama
from langchain_core.messages import SystemMessage,HumanMessage
from dotenv import load_dotenv
import os 
load_dotenv()

llm =ChatOpenAI(
    model=os.getenv("MODEL"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPENROUTER_API_KEY")
)
# llm=ChatOllama(
#     model="qwen3:4b",
#     base_url="http://localhost:11434"
# )
system_prompt = SystemMessage(
    content="""
    Summarize the given text into one short, concise paragraph.
    Preserve the key information and important technical terms.
    Remove repetition and unnecessary details.
    Do not add information that is not present in the original text.
    """
)
async def get_summary(text:str):
    messages = [
            system_prompt,
            HumanMessage(content=f"Summarize this text.\n\n{text}")
    ]
    try:
        res=await  llm.ainvoke(messages)
        return res.content
    except Exception as e:
        return f"error while summarising {str(e)}"

async def summarize_data(data):

    summarized_data=[]
    for item in data:
        page_content=item["page_content"]

        summary=await get_summary(page_content)

        summarized_data.append(
            {
                "page_content":summary,
                "metadata":item.get("metadata")
            }
        )

    with open("summarized.json","w",encoding="utf-8") as f:
        json.dump(summarized_data,f,indent=4,ensure_ascii=False)
    return {
        "message":"summarized the content of file ",
        "data":summarized_data
    }
