import pandas as pd

def load_excel(filepath):
    excel_data = pd.read_excel(filepath,sheet_name = None)
    return excel_data

def convert_to_documents(excel_data):
    documents=[]
    for sheet_name,dataframe in excel_data.items():
        dataframe = dataframe.fillna("")
        for _,row in dataframe.iterrows():
            document = f""" Sheet =  {sheet_name}"""
            for column, value in row.items():
                document+=f"{column}:{value}\n"
            documents.append({
                "text": document,
                "sheet": sheet_name,
                "metadata": row.to_dict()
            })
    return documents

