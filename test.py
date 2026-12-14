from tavily import TavilyClient
from dotenv import load_dotenv
load_dotenv()
from tools import web_search
import os 

tavily_client=TavilyClient(
    api_key=os.getenv("TAVILY_API_KEY")

)



# response=tavily_client.search(
#     query="find the latest news about ai ",

# )

# res=response["results"][0]
# content=res["content"]

# print(content)

print(web_search("find the latest news about ai"))