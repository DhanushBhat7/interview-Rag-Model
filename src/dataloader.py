import pandas as pd
from pathlib import Path

def load_excel(filepath):
    excel_data = pd.read_excel(filepath,sheet_name = None)
    return excel_data

def convert_to_documents(excel_data,year):
    documents=[]
    for sheet_name,dataframe in excel_data.items():
        dataframe = dataframe.fillna("")
        for _,row in dataframe.iterrows():
            if all(str(value).strip() == ""
                   for value in row.values):
                continue
            metadata = row.to_dict()
            metadata["Year"] = year

            document = f""" Sheet =  {sheet_name}\n"""
            for column, value in row.items():
                document+=f"{column}:{value}\n"
            documents.append({
                "text": document,
                "sheet": sheet_name,
                "metadata": row.to_dict()
            })
    return documents

def load_all_documents(data_folder):

    all_documents = []

    # Find all yearly Excel files
    excel_files = sorted(
        Path(data_folder).glob("knowledge_base_*.xls*")
    )

    for filepath in excel_files:

        # Extract year from filename
        year = int(filepath.stem.split("_")[-1])

        print(f"Loading: {filepath.name}")

        excel_data = load_excel(filepath)

        documents = convert_to_documents(
            excel_data,
            year
        )

        all_documents.extend(documents)

    return all_documents


