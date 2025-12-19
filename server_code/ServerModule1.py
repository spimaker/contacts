import pandas as pd
import anvil.server
from anvil.tables import app_tables

@anvil.server.callable
def get_data_from_csv():
  # Ensure the Data Files service is used correctly
  file_path = anvil.server.data_files['all_people.csv']

  # Read the CSV
  df = pd.read_csv(file_path)

  # Optional: Fill NaNs (DataTables don't like 'NaN' from Pandas)
  df = df.fillna('') 

  return df.to_dict(orient="records")

@anvil.server.callable
def import_csv_to_table():
  file_path = anvil.server.data_files['all_people.csv']
  df = pd.read_csv(file_path)
  df = df.fillna('') # Clean data for the database

  for record in df.to_dict(orient='records'):
    # This adds each row from your CSV into 'app_tables.contacts'
    # Ensure the column names in your CSV match your Table column names exactly
    app_tables.contacts.add_row(**record)

  return "Import Complete"  