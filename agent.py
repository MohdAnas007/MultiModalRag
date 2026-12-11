from langchain_core.messages import HumanMessage, ToolMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv
import os 
from utils.prompts import SystemPrompt
from tools import get_current_time
from tools import get_current_weather
from tools import get_rag_response
from tools import get_send_email
load_dotenv()



TOOLS = [
    {
        "type" : "function",
        "function" : {
            "name" : "get_current_time",
            "description" : "Returns the current date and time as a formatted string.",
            "parameters" : { "type" : "object", "properties" : {}},
        },
    },
    {
        "type":"function",
        "function":{
            "name":"get_current_weather",
            "description":"Returns the current weather in a city.",
            "parameters":{
                "type":"object",
                "properties":{
                    "city":{
                        "type":"string",
                        "description":"The city to get the weather for."
                    }
                },
            }
        }
    },
    {
        "type":"function",
        "function":{
            "name":"get_rag_response",
            "description":"Returns the RAG response for the query.",
            "parameters":{
                "type":"object",
                "properties":{
                    "query":{
                        "type":"string",
                        "description":"The query to get the RAG response for."
                    }
                },
            }
        }
    },
   
        
{
    "type": "function",
    "function": {
        "name": "get_send_email",
        "description": "Sends a professionally formatted HTML email to the specified recipient. Generate clean, responsive HTML with appropriate headings, paragraphs, spacing, lists, and styling. Also provide a plain-text version.",
        "parameters": {
            "type": "object",
            "properties": {
                "to_email": {
                    "type": "string",
                    "description": "The recipient's email address."
                },
                "subject": {
                    "type": "string",
                    "description": "A clear and relevant email subject."
                },
                "html_body": {
                    "type": "string",
                    "description": "The complete HTML content of the email. Use inline CSS for professional formatting."
                },
                "plain_body": {
                    "type": "string",
                    "description": "A plain-text version of the same email."
                }
            },
            "required": [
                "to_email",
                "subject",
                "html_body",
                "plain_body"
            ],
            "additionalProperties": False
        }
    }
}

]


FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time" : get_current_time,
    "get_current_weather":get_current_weather,
    "get_rag_response":get_rag_response,
    "get_send_email":get_send_email
}

llm =ChatOpenAI(
    model=os.getenv("MODEL"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPENROUTER_API_KEY")
)

llm_with_tools = llm.bind_tools(TOOLS)
def getToolAiresponse(query):
    
    message=[SystemMessage(content=SystemPrompt),HumanMessage(content=query)]

    result=llm_with_tools.invoke(message)

    if not result.tool_calls:
        return result.content


    message.append(result)


    for tool in result.tool_calls:
        toolname=tool["name"]
        args=tool['args']

        fnName=FUNCTION_NAME_TO_FUNCTION_MAP[toolname]
        res=fnName(**args)

        if toolname=="get_rag_response":
            return res

        message.append(
            ToolMessage(
                content=str(res),
                tool_call_id=tool["id"]
            )
        )


    response=llm_with_tools.invoke(message)


    return response.content

# [{'name': 'get_current_time', 'args': {}, 'id': 'call-02eff781-f6b1-4cb1-a827-3677e534badc', 'type': 'tool_call'}]
