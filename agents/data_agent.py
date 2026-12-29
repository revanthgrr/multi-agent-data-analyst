import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.llm_pick import pick_llm
from utils.etl_tools import ETLTools
from Models.schema import ETLAgentSchema, RouterAgentSchema, DataAgentSchema
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.graph import StateGraph, START, END
from langchain.tools import tool
from agents.etl_analyst import etl_analyst
from agents.sql_analyst import sql_analyst_graph


llm = pick_llm("medium")
llm_router = llm.with_structured_output(RouterAgentSchema)

# print(llm_router.invoke("i want to load the data and also want to know how many employes are working"))


def router_node(state:DataAgentSchema):
    message = state.messages[-1].content

    router_response = llm_router.invoke(message).model_dump()

    choice = router_response['answer']

    state.route_response = choice

    return state


def etl_node(state:DataAgentSchema):

    message = state.messages[-1].content

    response = etl_analyst.invoke({"messages":[HumanMessage(content=f"""{message}""")]})

    state.messages = state.messages + [response]

    return state

def sql_node(state:DataAgentSchema):

    message = state.messages[-1].content

    input_schema = {
        "messages": [],
        "user_ques": f"{message}",
        "curated_ques": "",
        "prompt_query_context": "",
        "generated_sqlQuery": "",
        "is_safe": "No",
        "comments": "",
        "sqlQuery_execution_result": "",
        "final_result": "",
    }

    response = sql_analyst_graph.invoke(input_schema)

    state.messages = state.messages + [response]

    return state


data_agent_graph = StateGraph(DataAgentSchema)

data_agent_graph.add_node("router_node",router_node)
data_agent_graph.add_node("sql_node",sql_node)
data_agent_graph.add_node("etl_node",etl_node)

data_agent_graph.add_edge(START, "router_node")

def router_choice(state:DataAgentSchema):

    if state.route_response == "sql":
        return "sql"
    else:
        return "etl"

data_agent_graph.add_conditional_edges(
    "router_node",
    router_choice,
    {
        "sql":"sql_node",
        "etl":"etl_node"
    }
)


data_agent = data_agent_graph.compile()


if __name__ == "__main__":

    from IPython.display import display, Image
    img = Image(data_agent.get_graph().draw_mermaid_png())
    os.makedirs("images", exist_ok=True)
    with open("images/data_agent_graph.png", "wb") as f:
        f.write(img.data)


