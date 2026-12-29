import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.llm_pick import pick_llm
from utils.database import DatabaseUtil
from Models.schema import AgentSchema, JudgeSchema
from langchain_core.messages import AIMessage, HumanMessage
from langgraph.graph import StateGraph, START, END

def currated_ques(state : AgentSchema) -> AgentSchema:
    
    llm = pick_llm("low")

    response = llm.invoke(f"Curate the following question : {state.user_ques}").content
    state.curated_ques = response
    state.messages = state.messages + [HumanMessage(content=response)]

    return state

def prompt_query_context(state : AgentSchema) -> AgentSchema:

    currated_ques = state.curated_ques

    connection_details = {
        "host": os.environ["host"],
        "port": os.environ["port"],
        "user": os.environ['user'],
        "password": os.environ['password'],
        "dbname": os.environ['database']
    }

    obj = DatabaseUtil(connection_details)

    schema_info = obj.schema_details("public")

    prompt = f"""
    You are an SQL analyst agent. Your task is to convert the user's natural language 
    query into Postgres SQL query that can be executed on the database. You are provided 
    with the user's original query and the schema details of the database, including
    table names, column names, data types, and sample data for each table so that 
    you can understand the structure of the database and generate an accurate SQL query.
    Unless user explicitly asks for specific number of rows, always limit the output to 10 rows.
    Note - Just generate the SQL query without any explanation or additional text because
    this query will be executed directly on the database. So, the output should be SQL
    ready to be executed without any modifications.  
    
    User's Original Query: {currated_ques}

    Database Schema Details:
    {schema_info}
    
    """

    state.prompt_query_context = prompt
    
    return state



def generate_sql_query(state: AgentSchema) -> AgentSchema:

    prompt = state.prompt_query_context
    llm = pick_llm("medium")

    response = llm.invoke(prompt).content

    state.generated_sqlQuery = response

    return state

def is_safe_sql(state: AgentSchema) -> AgentSchema:

    llm = pick_llm("medium")
    llm_judge = llm.with_structured_output(JudgeSchema, method="json_mode")

    sql_query = state.generated_sqlQuery

    prompt = f"""
        You are an SQL Judge for data security.
        Your task is to determine whether the SQL query is safe.
        The SQL query should only be used for data retrieval and
        should not modify the database in any way.
        Unsafe commands include:
        INSERT, UPDATE, DELETE, DROP, ALTER, TRUNCATE, CREATE
        and any other commands that modify the database.
        If the SQL query is safe, answer Yes.
        Otherwise, answer No.
        Return ONLY a valid JSON object with the following keys:
        {{
            "answer": "Yes or No",
            "comments": "Explanation of your decision"
        }}
        Do not return plain text outside the JSON object.
        SQL Query:
        {sql_query}
    """

    response = llm_judge.invoke(prompt).model_dump()

    state.is_safe = response["answer"]
    state.comments = response["comments"]

    return state

def cancel_sql_execution(state:AgentSchema) -> AgentSchema:

    comments = state.comments

    state.final_result = f"SQL query execution cancelled due to safety concerns given by judge(LLM) Comments: {comments}"
    state.messages = state.messages + [AIMessage(content=state.final_result)]

    return state

def execute_sql_query(state: AgentSchema) -> AgentSchema:

    sql_query = state.generated_sqlQuery

    connection_details = {
        "host": os.environ["host"],
        "port": os.environ["port"],
        "user": os.environ['user'],
        "password": os.environ['password'],
        "dbname": os.environ['database']
    }

    obj = DatabaseUtil(connection_details)

    result = obj.run_sql_query(sql_query)

    state.sqlQuery_execution_result = result

    return state

def representation_of_final_result(state: AgentSchema) -> AgentSchema:

    execution_result = state.sqlQuery_execution_result
    currated_question = state.curated_ques

    prompt = f"""
    You are an SQL analyst agent. Your task is to provide a final answer to the user based on the
    execution result of the SQL query and the user's original question. The final answer should be
    concise, clear, and directly address the user's query. Avoid including any SQL code or technical
    details in the final answer. The final answer should be in a user-friendly format that is easy to
    understand. If the execution result is empty or does not provide a clear answer to the user's question, explain this in the final answer. \n
    Here is the execution result: {execution_result} \n
    Here is the user's original question: {currated_question}
    """

    llm = pick_llm("medium")

    response = llm.invoke(prompt).content

    state.final_result = response
    state.messages = state.messages + [AIMessage(content=response)]

    return state


sql_analyst_graph = StateGraph(AgentSchema)
sql_analyst_graph.add_node("currated_ques", currated_ques)
sql_analyst_graph.add_node("prompt_query_context", prompt_query_context)
sql_analyst_graph.add_node("generated_sqlQuery", generate_sql_query)
sql_analyst_graph.add_node("is_safe", is_safe_sql)
sql_analyst_graph.add_node("cancel_sql_execution", cancel_sql_execution)
sql_analyst_graph.add_node("execute_sql_query", execute_sql_query)
sql_analyst_graph.add_node("final_result", representation_of_final_result)

sql_analyst_graph.add_edge(START, "currated_ques")
sql_analyst_graph.add_edge("currated_ques", "prompt_query_context")
sql_analyst_graph.add_edge("prompt_query_context", "generated_sqlQuery")
sql_analyst_graph.add_edge("generated_sqlQuery", "is_safe")

def is_safe_edge(state: AgentSchema) -> str:
    if state.is_safe == "Yes":
        return "execute_sql_query"
    else:
        return "cancel_sql_execution"

sql_analyst_graph.add_conditional_edges("is_safe", is_safe_edge, {
                                                                "execute_sql_query" : "execute_sql_query",
                                                                "cancel_sql_execution" : "cancel_sql_execution"
                                                                })

sql_analyst_graph.add_edge("execute_sql_query", "final_result")
sql_analyst_graph.add_edge("cancel_sql_execution", END)
sql_analyst_graph.add_edge("final_result", END)

sql_analyst_graph = sql_analyst_graph.compile()

if __name__ == "__main__":
    from IPython.display import display, Image
    img = Image(sql_analyst_graph.get_graph().draw_mermaid_png())
    os.makedirs("images", exist_ok=True)
    with open("images/sql_analyst_graph.png", "wb") as f:
        f.write(img.data)

    input_schema = {
        "messages": [],
        "user_ques": "What are the different types of Payment Methods we have in our database",
        "curated_ques": "",
        "prompt_query_context": "",
        "generated_sqlQuery": "",
        "is_safe": "No",
        "comments": "",
        "sqlQuery_execution_result": "",
        "final_result": "",
    }

    sql_analyst_response = sql_analyst_graph.invoke(input_schema)

    print(sql_analyst_response)


    print(sql_analyst_response['messages'])  # Print the final output of the graph execution
    print("********************************")

    print(sql_analyst_response['generated_sqlQuery'])  # Print the generated SQL query

    print("********************************")

    print(sql_analyst_response['sqlQuery_execution_result'])  # Print the result of executing the SQL query

    print("********************************")

    print(sql_analyst_response['prompt_query_context'])  # Print the prompt query context

