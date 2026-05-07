from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage , HumanMessage , AIMessage ,ToolMessage
from langchain_core.tools import tool
import json
import os
from pydantic import BaseModel
from typing import List
from dotenv import load_dotenv
load_dotenv()
api=os.getenv("api_key")


if api:
    model=ChatOpenAI(
        base_url="https://api.groq.com/openai/v1",
        model="openai/gpt-oss-20b",
        api_key=api
    )
else:
    print("api key not workin")
class AgentResponse(BaseModel):
    response:str
    tool:str
    args:List[str]
structured=model.with_structured_output(AgentResponse)

class agent:
    def __init__(self):
        self.history=[]
        self.tasks=[]
        self.memory={}
        def add(task:str)->str:
            self.tasks.append(task)
            return f"{task} added!!"
        def remember(arg:list)->str:
            self.memory[arg[0]]=arg[1]
            return f"{arg[0]} remembred!!"
        self.tools={"add":add,"remember":remember}
    def ai(self,prompt:str):
        system_prompt=(f"""you are a helpful ai assistant with conversational memory and you have access to tools: tool name "add" : Add a task to the user's task list / and tool name "remember":Remember something about the user [key,value]
                        you can execute and you can list those tasks here they are : {self.tasks}""")
        self.history.append(HumanMessage(content=prompt))
        messages=[
            SystemMessage(content=system_prompt)
        ]+self.history
        try:
            response=structured.invoke(messages)
        except:
            return "model didnt return reponse"
        self.history.append(AIMessage(content=response.response))
        if response.tool in self.tools.keys():
            print(response.tool)
            print(response.args)
            self.tools[response.tool](response.args)
            
        return response.response
        

ahmed=agent()



x=""
while (x!="exit"):
    x=input("""am your helpful assistant , how can i help you today?
    >""")
    response=ahmed.ai(x)
    print(">",response)
    
    