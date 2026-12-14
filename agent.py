from langchain_core.messages import HumanMessage, ToolMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv
import os 
from tools import web_search
from utils.prompts import SystemPrompt
from tools import get_current_time
from tools import get_current_weather
from tools import get_rag_response
from tools import get_send_email
from tools import create_task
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
    },
    } ,
    {
        "type": "function",
        "function": {
            "name": "create_task",
            "description": (
                "Schedules a task to be executed automatically at a specified "
                "date and time. Use this when the user requests a reminder or "
                "future automation. The task is saved with pending status and "
                "executed later by the background scheduler. This tool only "
                "schedules tasks; it does not execute them immediately."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "task_name": {
                        "type": "string",
                        "description": "A short name for the task."
                    },
                    "run_at": {
                        "type": "string",
                        "description": "Execution date and time in ISO 8601 format with timezone."
                    },
                    "email": {
                        "type": ["string", "null"],
                        "description": "Recipient email address if required, otherwise null."
                    },
                    "task_description": {
                        "type": "string",
                        "description": "Detailed instructions describing what the agent should do."
                    }
                },
                "required": [
                    "task_name",
                    "run_at",
                    "email",
                    "task_description"
                ],
                "additionalProperties": False
            }
        }
    },
    {
    "type": "function",
    "function": {
        "name": "web_search",
        "description": (
            "Searches the internet for relevant information using Tavily. "
            "Use this tool when the user requests current information, "
            "recent news, technical documentation, or online research. "
            "Provide a clear search query. The tool returns up to three "
            "relevant results containing titles, URLs, and webpage content. "
            "Analyze the returned results and use them to answer the user's "
            "question. For straightforward queries, one search is normally "
            "sufficient. Do not repeat the same search query. Only perform "
            "another search if the existing results are insufficient."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The specific information to search for."
                }
            },
            "required": ["query"],
            "additionalProperties": False
        }
    }
}
]


FUNCTION_NAME_TO_FUNCTION_MAP = {
    "get_current_time" : get_current_time,
    "get_current_weather":get_current_weather,
    "get_rag_response":get_rag_response,
    "get_send_email":get_send_email,
    "create_task":create_task,
    "web_search":web_search
}

llm =ChatOpenAI(
    model=os.getenv("MODEL"),
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("OPENROUTER_API_KEY")
)

llm_with_tools = llm.bind_tools(TOOLS)


def execute(tool):

    toolname=tool["name"]
    args=tool['args']

    fnName=FUNCTION_NAME_TO_FUNCTION_MAP.get(toolname)
    

    if not fnName:
        return f"Tool {toolname} not found"

    try:
        result=fnName(**args)
        if fnName=="get_rag_response":
            return str(result.content)

        
        return str(result)

    except Exception as e:

        return f"Tool execution failed: {str(e)}"



def getToolAiresponse(query):
    
    message=[SystemMessage(content=SystemPrompt),HumanMessage(content=query)]


    MAX_RETRIES=5

    for i in range(MAX_RETRIES):
        
        response=llm_with_tools.invoke(message)

        if not response.tool_calls:
            return response.content

        message.append(response)

        

        for tools in response.tool_calls:
            result=execute(tools)
            message.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tools["id"]
                )
            )

        
        
    return  "I could not complete your request within the tool execution limit."
       