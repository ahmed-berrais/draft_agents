from langchain_openai import ChatOpenAI
import os
from langchain_core.messages import SystemMessage ,HumanMessage
from dotenv import load_dotenv
load_dotenv()
api=os.getenv("api_key")
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_cohere import CohereEmbeddings
import getpass
if not os.getenv("COHERE_API_KEY"):
    os.environ["COHERE_API_KEY"] = getpass.getpass("Enter your Cohere API key: ")
embedding=CohereEmbeddings(model="embed-english-v3.0")
from langchain_community.vectorstores import FAISS
loader=TextLoader("DiSports.txt")
doc=loader.load()
splitter=RecursiveCharacterTextSplitter(chunk_size=200,chunk_overlap=20)
chunkS=splitter.split_documents(doc)

vector_store=FAISS.from_documents(chunkS,embedding)


model=ChatOpenAI(
    base_url="https://api.groq.com/openai/v1",
    model="openai/gpt-oss-20b",
    api_key=api
)

class agent:
    def __init__(self):
        self.history=[]
    def ai(self,prompt):
        result=vector_store.similarity_search(prompt,k=3)
        contents=[r.page_content for r in result]
        content=". ".join(contents)
        system_p = f"""You are a sport and health coach and assistant.
Answer using the provided context as your main source.
If the context is relevant but incomplete, you can expand slightly.
If the context is completely unrelated, say 'I don't know'.
Context: {content}"""
        self.history.append(HumanMessage(content=prompt))
        messages=[
            SystemMessage(content=system_p)
        ]+self.history
        try:
            response=model.invoke(messages)
        except:
            print("error")

            return ""
        print(content)    
        return response.content
ahmed=agent()
x=""
while(x!="exit"):
    x=input("enter prompt: ")
    response=ahmed.ai(x)
    print(">",response)
