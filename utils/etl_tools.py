import os
import requests
import pandas as pd



class ETLTools:
    
    def extract_load_tool(self, url:str, output_folder:str, format:str) -> str:
        """
        This tool is designed to extract data from a given URL and load it into a specified output format. 
        The tool takes two parameters: the URL from which to extract data and the desired output format for the extracted data.
        
        Parameters:
        - url (str): The URL from which to extract data. This should be a valid web address pointing to the data source.
        - output_format (str): The desired format for the extracted data. This could be formats like 'csv', 'json', 'xml', etc.
        - format (str): The format of the data to be extracted.

        Returns:
        - str: A message indicating the success or failure of the extraction and loading process, along with any relevant details.
        
        Example Usage:
        result = extract_load_tool("https://example.com/data", "csv")
        print(result)
        """

        format = format.lower()
        if format not in {"csv", "json", "parquet"}:
            return f"Unsupported output format: {format}. Please choose from 'csv', 'json', or 'parquet'."

        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        output_folder = os.path.join(project_root, output_folder)

        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()

        file_name = os.path.join(output_folder, f"extracted_data.{format}")
        os.makedirs(output_folder, exist_ok=True)

        df = pd.json_normalize(data["results"] if isinstance(data, dict) and "results" in data else data)


        if format == "csv":
            df.to_csv(file_name,index=False)
        elif format == "json":
            df.to_json(file_name, orient='records', lines=True)
        elif format == "parquet":
            df.to_parquet(file_name, index=False)
        
        return f"Data extracted from {url} and saved to {file_name} in {format} format."

    def transform_load_context(self, file_path:str):
        """
        This tool transforms the data from the specified file and loads it into the
        desired location (output_folder).

        Args:
            file_path (str): The path to the file containing the data to be transformed.
        Returns:
            str: A message indicating the success or failure of the operation.
        """

        if not os.path.isfile(file_path):
            return f"File not found: {file_path}"

        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == ".csv":
            df = pd.read_csv(file_path)
        elif file_extension == ".json":
            df = pd.read_json(file_path, lines=True)
        elif file_extension == ".parquet":
            df = pd.read_parquet(file_path)
        else:
            return f"Unsupported file format: {file_extension}. Please choose from 'csv', 'json', or 'parquet'."
        
        top_3_rows = str(df.head(3))
        
        return top_3_rows

    def execute_code(self, code:str):
        """
        This tool executes the provided code and returns the output.

        Args:
            code (str): The code to be executed.
        Returns:
            str: The output of the executed code or an error message if execution fails.
        """

        try:
            exec(code, {"pd": pd})
        except Exception as e:
            return f"Error executing code: {e}"

        return f"Code executed successfully."


if __name__ == "__main__":
    obj = ETLTools()

    print(obj.transform_load_context("data/extract/extracted_data.csv"))


    

