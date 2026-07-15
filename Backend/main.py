from fastapi import FastAPI
from typing import Annotated
from pydantic import BaseModel,Field
import mysql.connector
import scraping
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import summary
import os
from dotenv import load_dotenv


load_dotenv()  # loads environment variables from .env

conn = mysql.connector.connect(
    # host=os.getenv("DB_HOST"),
    # user=os.getenv("DB_USER"),
    # password=os.getenv("DB_PASSWORD"),
    # database=os.getenv("DB_NAME")

    host='127.0.0.1',
    user='root',
    password='Rupesh2005@',
    database='flipkart'

)







cursor = conn.cursor()
# cursor.execute(
#     "INSERT INTO users_company (user_name, password, company_tag) VALUES (%s, %s, %s)",
#     ('raja', 'raja2005@', 'automobiles')
# )
# conn.commit()

app=FastAPI()
# cursor.execute(("SELECT * FROM users_company WHERE user_name=%s AND password=%s"),('silu','silu2005@'))
# data=cursor.fetchone()
# print(data[2])

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # or specify domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Item(BaseModel):
    name: Annotated[str,Field(description="Name of the user")]
    password: Annotated[str,Field(description="Password of the user")]
    target:Annotated[str,Field(description="Target translated language")]

@app.post('/card_data')
def card_data(item:Item):
    item=item.model_dump()
    cursor.execute(("SELECT * FROM users_company WHERE user_name=%s AND password=%s"),(item['name'],item['password']))
    data=cursor.fetchall()
    final_data=[]
    for value in data:
        img_links,card_tag_text,cardHeadLineText,cardSubheadText,timeStamptext=scraping.card_data(value[2],item['target'])
        final_data.append({"tag":value[2],"img_links":img_links,"card_tag_text":card_tag_text,"cardHeadLineText":cardHeadLineText,"cardSubheadText":cardSubheadText,"timeStamptext":timeStamptext})
    
    


    
    return JSONResponse(status_code=200,content=final_data)

@app.post('/summary_data')
def summary_data(item:Item):
    item=item.model_dump()
    cursor.execute(("SELECT * FROM users_company WHERE user_name=%s AND password=%s"),(item['name'],item['password']))
    data=cursor.fetchall()
    final_data=[]
    for value in data:
        summary_list=summary.summaryData(value[2],item['target'])
        final_data.append({"tag":value[2],"summary_list":summary_list})
    return JSONResponse(status_code=200,content=final_data)

class chat(BaseModel):
    name: Annotated[str,Field(description="Name of the user")]
    password: Annotated[str,Field(description="Password of the user")]
    question: Annotated[str,Field(description="Questions of the user")]

@app.post('/chatbot')
def chatbot(item:chat):
    item=item.model_dump()
    cursor.execute(("SELECT * FROM users_company WHERE user_name=%s AND password=%s"),(item['name'],item['password']))
    data=cursor.fetchall()
    tag=[item[2] for item in data]

    bot_response=summary.chatbot(item["name"],item["question"],tag,item['target'])

    return JSONResponse(status_code=200,content=bot_response)





