import pandas as pd
import anvil.server
from anvil.files import data_files
from anvil.tables import app_tables

@anvil.server.callable
def get_data_from_csv():
  try:
    # 1. On Hobby tier, this returns a string (the file path)
    csv_path = data_files['all_people.csv']

    # 2. Pass the path directly to pandas
    df = pd.read_csv(csv_path)

    # 3. Clean the data (Crucial: replace NaN with empty strings)
    df = df.fillna('')

    # 4. Import into your table
    # REPLACE 'contacts' with your actual table name
    for record in df.to_dict(orient='records'):
      app_tables.contacts.add_row(**record)

    return f"Successfully imported {len(df)} rows."

  except Exception as e:
    return f"Error during import: {str(e)}"

    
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