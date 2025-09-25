import time
from typing import Annotated, TypedDict

import langchain_experimental.utilities
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_community.tools import ShellTool, ListDirectoryTool
import os
from langchain.chat_models import init_chat_model
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.messages import HumanMessage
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



class State(TypedDict):
    messages: Annotated[list, add_messages]


# Initialize the language model
llm = init_chat_model("google_genai:gemini-2.0-flash")
# Bind tools to the LLM

# Define the chatbot node
def chatbot(state: State):
    return {"messages": [llm.invoke(state["messages"])]}


# Define the graph
graph_builder = StateGraph(State)

# Add the chatbot node
graph_builder.add_node("chatbot", chatbot)





# Add edges for the main flow
graph_builder.add_edge(START, "chatbot")


# Compile the graph
graph = graph_builder.compile()

# Invoke the graph with a starting message
result = graph.invoke({"messages": [HumanMessage(content=f'What is the best way to dance ')]})

# Print the final message from the graph's output
voice = result["messages"][-1]
print(voice.pretty_print())
#
# # Bind tools to the LLM
# llm_with_tools = llm.bind_tools([
#     ListDirectoryTool(),
#     ShellTool(),
#     TavilySearch(max_results=5)
# ])
#
# # Define the chatbot node
# def chatbot(state: State):
#     return {"messages": [llm_with_tools.invoke(state["messages"])]}
#
#
# # Define the graph
# graph_builder = StateGraph(State)
#
# # Add the chatbot node
# graph_builder.add_node("chatbot", chatbot)
#
# # Add the tool node
# tool_node = ToolNode(tools=[
#     ListDirectoryTool(),
#     ShellTool(),
#
# ])
# graph_builder.add_node("tools", tool_node)
#
# # Add conditional edges
# graph_builder.add_conditional_edges(
#     "chatbot",
#     tools_condition,
# )
#
# # Add edges for the main flow
# graph_builder.add_edge(START, "chatbot")
# graph_builder.add_edge("tools", "chatbot")
#
# # Compile the graph
# graph = graph_builder.compile()
#
# # Invoke the graph with a starting message
# result = graph.invoke({"messages": [HumanMessage(content=f'Can you find the placement coordinator of sahyadri collage of engineering and management Adyar Managalure?')]})
#
# # Print the final message from the graph's output
# voice = result["messages"][-1]
# print(voice.pretty_print())