from langchain_core.messages import HumanMessage
from agents.data_agent import data_agent


def run_agent(query: str):
    print(f"\n=== Query ===\n{query}")
    response = data_agent.invoke(
        {
            "messages": [HumanMessage(content=query)],
            "route_response": "",
        }
    )
    print(f"\n=== Routed To ===\n{response['route_response']}")
    print(f"\n=== Response ===\n{response['messages'][-1]}")
    return response


if __name__ == "__main__":
    # Test 1: SQL Analyst route
    run_agent("What are the different types of Payment Methods we have in our database?")

    # Test 2: ETL Analyst route (uncomment to run)
    # run_agent(
    #     "Extract data from the API endpoint 'https://pokeapi.co/api/v2/pokemon' "
    #     "and save it to 'data/extract' folder in csv format."
    # )

    # Test 3: ETL Transform route (uncomment to run)
    # run_agent(
    #     "Transform the data stored in 'd:\\RR\\dataAgent\\data\\extract\\extracted_data.csv' "
    #     "and save the transformed data in 'd:\\RR\\dataAgent\\data\\transform' in csv format. "
    #     "Filter the data to show bulbasaur pokemon only."
    # )
