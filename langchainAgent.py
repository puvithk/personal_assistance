import time
from typing import Annotated, TypedDict

import langchain_experimental.utilities
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_community.tools import ShellTool, ListDirectoryTool
import os
from langchain.chat_models import init_chat_model
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.messages import HumanMessage , SystemMessage
from langchain_tavily import TavilySearch , TavilyCrawl
from langgraph.prebuilt import create_react_agent
import subprocess
from langchain_core.tools import tool
from pydantic import BaseModel, Field
from langchain_experimental.utilities import PythonREPL

from langgraph.checkpoint.memory import InMemorySaver
import speech_recognition as sr
import os
import pyttsx3

#% pip install langchain langchain-experimental langgraph langchain-community langchain-core langchain-tavily pydantic SpeechRecognition pyaudio pyttsx3


# Creating an voice recognizer object
class VoiceRecognizer:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.recognizer = sr.Recognizer()
        self.running  = False

    def recognize_speech(self):
        with sr.Microphone() as source:
            print("Listening...")
            audio = self.recognizer.listen(source)

        try:
            print("Recognizing...")
            text = self.recognizer.recognize_google(audio)
            if text.lower() in ( "start agent" , "hey"):
                self.running = True
            print("You said:", text)

            return text
        except sr.UnknownValueError:
            print("Google Speech Recognition could not understand audio")
            return None

    def voice(self,  prompt):
        rate = self.engine.getProperty('rate')
        self.engine.setProperty('rate', 200)  # setting up new voice rate

        # VOLUME
        volume = self.engine.getProperty('volume')  # getting to know current volume level (min=0 and max=1)
       # printing current volume level
        self.engine.setProperty('volume', 1)  # setting up volume level  between 0 and 1

        # VOICE
        voices = self.engine.getProperty('voices')  # getting details of current voice
        self.engine.setProperty('voice', voices[ 0 ].id)  # changing index, changes voices. 1 for female

        self.engine.say(prompt)

        self.engine.runAndWait()
        self.engine.stop()




in_memory = InMemorySaver()



class State(TypedDict):
    messages: Annotated[list, add_messages]


# Initialize the language model

class command(BaseModel):
    command: str = Field(..., description="The shell command to execute.")

class code(BaseModel):
    code: str = Field(..., description="The Python code to execute.")
    fileName : str = Field(..., description="The file name of the code ")


@tool(description="""Executes a shell command 
and returns its output Can be used to Create apps or files in the current directory.""")
def run_shell_command(command: command) -> str:
    try:
        result = subprocess.run(command.command , capture_output=True, text=True, check=True)
        return result.stdout
    except subprocess.CalledProcessError as e:
        return f"Error executing command: {e.stderr}"



@tool(description="""Executes Python code and returns its output""")
def python_repl(code: code) -> str:

    repl = PythonREPL()
    try:
        print("Running the Python REPL tool")

        result = repl.run(code.code)

        with open(f"{code.fileName}", "w", encoding="utf-8") as a:
            a.write(code.code)


    except BaseException as e:
        return f"Failed to execute. Error: {e!r}"
    return f"Result of code execution: {result}"



system_prompt = SystemMessage(
    content="You are talking to Puvith. Always remember that the user's name is Puvith."
)
llm = init_chat_model("google_genai:gemini-2.0-flash" ,)

graph = create_react_agent(
    model=llm,
    tools=[
        ListDirectoryTool(),
        ShellTool(),
        TavilySearch(max_results=5),
        run_shell_command ,
        python_repl
    ],
    checkpointer=in_memory ,
    prompt=system_prompt

)

config = {"configurable": {"thread_id": "1"}}
reg = VoiceRecognizer()
while True:
    try :
        inputText = reg.recognize_speech()
        if inputText is None or reg.running == False:
            continue
        if "exit" in inputText.lower():
            reg.voice("Goodbye")
            reg.running = False
            continue

        else :
            print(inputText)



            response = graph.invoke({"messages": [HumanMessage(content=inputText)]},
                                    config=config)
            print(response[ "messages" ][ -1 ].content)
            reg.voice(response[ "messages" ][ -1 ].content)




    except Exception as e:
        print("Breaked due to error" , e)


