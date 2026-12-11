from datetime import datetime
import requests
import os 
from query import handleQuery
import base64
from emailservice import send_email
from generateAiResponse import getAiResponse
def get_current_time():

    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")



def get_current_weather(city:str):
    url=f"https://wttr.in/{city}?format=2"
    response=requests.get(url,timeout=5)

    return response.text




def get_send_email(to_email, subject, html_body, plain_body):

    try:
        result = send_email(
            to=to_email,
            subject=subject,
            html_body=html_body,
            plain_body=plain_body
        )

        return result

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def get_rag_response(query:str):
    os.makedirs("./images", exist_ok=True)

    result=handleQuery(query)
    
    context=result["Context"]
    image=result["Images"]
    if len(image)>0:
        print("image found in the chunks ")



    for idx, img in enumerate(image):
        image_bytes=base64.b64decode(img)
        with open(f"./images/image_{idx}.png","wb")as f:
            f.write(image_bytes)



    Airesponse=getAiResponse(context,query,image)


    if image:
        return {
            "response":Airesponse,
            "image":image
        }

    return {
        "response":Airesponse,
        "image":None
    }