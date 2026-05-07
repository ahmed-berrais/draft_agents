import requests
from  dotenv import load_dotenv
import os
import json as j
load_dotenv()
openrouter=os.getenv("api_key")
if not openrouter:
    print("openrouter api key not found")
class agent:
    def __init__(self):
        self.tasks=[]
        self.history=[]
        self.memory={}
    def add(self,args):
        self.tasks.append(" ".join(args))
    def remember(self,args):
        self.memory[args[0]]=" ".join(args[1:])
    def ai(self,prompt:str):
        self.history.append({"role":"user","content":prompt})
        system_prompt=("""You are an assistant with tool execution you have this set of tools:
> add task with "add args" command (add task)
> add a knwoledge to memory with "remember" command (remember args)
instruction: define what tool to call and their args and when to call them and when to leave it blank from user output.
return in structured output
return only this, nothing else:
{
    "response": "...",
    "tool": "...",
    "args": "..." 
}
examples:
user: "add that i have to work tomorrow"
output: {"response": "Task added!", "tool": "add", "args": ["work tomorrow"]}

user: "hi how are you "
output: {"response": "Hi!how can i help you", "tool": "", "args": []}

user: "remember that my city is Tunis"
output: {"response": "Got it!", "tool": "remember", "args": ["city", "Tunis"]}"""
                 
f"you also have this knwoledge you can consult where you can find user tasks {self.tasks} and knowledge about user {self.memory}")
        url="http://localhost:1234/v1/chat/completions"
        json={
            "messages":[
                {"role": "system", "content":system_prompt}
            ]+self.history,
            "model":"llama-3.2-3b-instruct",
            "temperature":0.7,
            "stream": False
        }
        headers={
            "Content-Type":"application/json"
        }
        try:
            response=requests.post(url,headers=headers,data=j.dumps(json))
        except:
            print("network connection error")
            return "","",[]
        data=response.json()#converts the raw response text into a Python dictionary
        try :    
            s=data["choices"][0]["message"]["content"]
        except:
            return j.dumps(data,indent=2),"",[]
        try:
            structured=j.loads(s)
        except:
            return s,"",[]
        r=structured["response"]
        command=structured["tool"]
        args=structured["args"]
        self.history.append({"role":"assistant","content":s})
        return r,command,args

ahmed=agent()
commands={"add":ahmed.add,"remember":ahmed.remember}
    
x=""
while (x!="exit"):
    x=input("""am your helpful assistant , how can i help you today?
    >""")
    response,command,args=ahmed.ai(x)
    if command in commands.keys():
        commands[command](args)
    print(">",response)
    print(ahmed.history)
