import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from ollama import chat
from transformers import pipeline
import torch
#from contextlib import AsycExitStack
from langchain_ollama import ChatOllama

async def client():
    server_params=StdioServerParameters(command="python",args=["mcp_server.py"])
    async with stdio_client(server_params) as (read_stream,write_stream):
        async with ClientSession(read_stream,write_stream) as session:
            await session.initialize()
            tools_available=await session.list_tools()
            #print(tools_available[0].tools)
            #print("Printing tools available", tools_available.tools)
            tools_list=[]
            for tool in tools_available.tools:
                #print(tool)
                tools_list.append({"type":"function","function":{"name":tool.name,"description":tool.description,"parameters":{ "type":"object","properties":tool.inputSchema['properties'],"required":tool.inputSchema['required']}}})
                #print(tool.inputSchema['properties'])
                #print(tool.inputSchema['required'])
                #print("\n")
            #print(tools_list)
            system_prompt=f""" You are a helpful assistant, you react for the user query by using the following method 
                1. Think about the user query to generate the user task
                2. Check if the tools listed to you are useful to fullfill the usertask, if so output the tool details which is most suited to resolve the task
                3. again you will called with the tool output, parse the tool output and update the user accordingly, you no need to add your own information. you can just update the user with the tool output as such
                for example if the tool was "1000", then you should respond only with the "1000". you are not supposed convert value into dollars.
                In case if you are not sure about the user query """

            user_query=input("Enter your prompt: ")
            system_message={"role":"System","content":system_prompt}
            user_message={"role":"user","content":user_query}
            response=chat(model="enigma:latest",messages=[system_message,user_message],tools=tools_list)
            #print(response.message)
            #print("--------------------------------\n")
            #print(response['message']['tool_calls'])
            tool_use=response['message']['tool_calls']
            function_name=tool_use[0]['function']['name']
            function_args=tool_use[0]['function']['arguments']
            print(function_name,function_args)
            result=await session.call_tool(function_name,arguments=function_args)
            print(result.content[0].text)
            print(result)
            tool_message={"role":"tool","content":"The tool provides the following response"+result.content[0].text}
            response=chat(model="enigma:latest",messages=[system_message,user_message,tool_message],tools=tools_list)
            #model=ChatOllama(model="llama3.2")
            #sys_message=("system",system_prompt)
            #usr_que=("human",user_query)
            #tool_message=("tool",str(result.content[0].text))
            #new_messages=[sys_message,usr_que,tool_message]
            #response=model.invoke(new_messages)
            print(response.message)
            #exit_stack=AsycExitStack()
            #await exit_stack.aclose()
            session.close()

if __name__=="__main__":
    asyncio.run(client())
       
