from langchain_groq import ChatGroq
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file

def pick_llm(level:str):
    """
    Function to select the appropriate LLM model based on the specified level.

    Args:
        level (str): The level of the LLM model to be selected. 
                     It can be one of the following: "low", "medium", "high".

    Returns:
        str: The name of the selected LLM model.
    """
    if level == "low":
        llm = ChatGroq(model="openai/gpt-oss-20b",temperature=0)
    elif level == "medium":
        llm = ChatGroq(model="openai/gpt-oss-20b",temperature=0)
    elif level == "high":
        llm = ChatGroq(model="openai/gpt-oss-20b",temperature=0)
    else:
        raise ValueError("Invalid level specified. Choose from 'low', 'medium', or 'high'.")

    return llm


if __name__ == "__main__":
    # Example usage of the pick_llm function
    obj = pick_llm("low")
    print(obj.invoke("Hello, how are you?"))
