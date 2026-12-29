import psycopg2

class DatabaseUtil:

    def __init__(self, db_config):
        self.db_config = db_config

        try:
            self.connection = psycopg2.connect(**db_config)
        except Exception as e:
            print(f"Error connecting to the database: {e}")
            self.connection = None
        
    def schema_details(self, schema_name):
            schema_info_context = ""

            connection = self.connection
            cursor = connection.cursor()

            schema_info_context += f"Schema Name: {schema_name}\n"

            cursor.execute(f"SELECT table_name FROM information_schema.tables WHERE table_schema = %s", (schema_name,))
            table_list = cursor.fetchall()

            for table in table_list:
                table_name = table[0]
                
                schema_info_context += f"\nTable Name: {table_name}\n"

                cursor.execute("SELECT column_name, data_type FROM information_schema.columns WHERE table_name = %s;", (table_name,))
                columns_list = cursor.fetchall()

                for column in columns_list:

                    column_name = column[0]
                    data_type = column[1]

                    schema_info_context += f"Column Name: {column_name}, Data Type:{data_type}"

                cursor.execute(f"SELECT * FROM {schema_name}.{table_name} LIMIT 5;")
                sample_data = cursor.fetchall()

                schema_info_context += f"\nSample Data: \n"

                for row in sample_data:
                    schema_info_context += f"{row}\n"

            cursor.close()
            connection.close()

            return schema_info_context
    
    def run_sql_query(self, sql_query):
        connection = self.connection
        cursor = connection.cursor()

        try:
            cursor.execute(sql_query)
            connection.commit()
            result = cursor.fetchall()
            return str (result)
        except Exception as e:
            print(f"Error executing SQL query: {e}")
            return None
        finally:
            cursor.close()
            connection.close()

