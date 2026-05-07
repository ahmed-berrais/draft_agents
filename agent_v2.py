from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage , HumanMessage , AIMessage 
import json
model=ChatOpenAI(
    base_url="http://192.168.1.17:1234/v1",
    model="llama-3.2-3b-instruct",
    api_key="lm_studio"

)

class agent:
    def __init__(self):
        self.history=[]
        self.tasks=[]
        self.memory={}
        self.system_prompt=("""You are an assistant with tool execution you have this set of tools:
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
    def add(self,args):
        self.tasks.append(" ".join(args))
    def remember(self,args):
        self.memory[args[0]]=" ".join(args[1:])
    def ai(self,prompt:str):
        self.history.append(HumanMessage(content=prompt))
        messages=[
            SystemMessage(content=self.system_prompt)
        ]+self.history
        response=model.invoke(messages)
        self.history.append(AIMessage(content=response.content))
        try:
            s=json.loads(response.content)
        except:
            return response.content,"",[]
        r=s["response"]
        command=s["tool"]
        args=s["args"]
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
    