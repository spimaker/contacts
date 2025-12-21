"""
import anvil.tables as tables
from anvil.tables import app_tables
import anvil.server
from datetime import datetime
import csv
import io
#
# search for record
#
@anvil.server.callable
def search_for_record(first, last, home_phone, mobile, home_email, home_city):
  # 1. Create an empty dictionary for filters
  search_criteria = {}

  # 2. Only add items if they are not None (and not empty strings)
  if first:
    search_criteria['first_name'] = first  # Replace 'first_name' with your actual column name
  if last:
    search_criteria['last_name'] = last    # Replace 'last_name' with your actual column name
  if home_phone:
    search_criteria['home_phone'] = home_phone
  if mobile:
    search_criteria['mobile'] = mobile
  if home_email:
    search_criteria['home_email'] = home_email
  if home_city:
    search_criteria['home_city'] = home_city

    # 3. Use ** to unpack the dictionary into keyword arguments
    # This is equivalent to: .search(first_name="John", last_name="Doe")
  return app_tables.contacts.search(**search_criteria)

#
# add record
#
@anvil.server.callable
def add_record():
  search = ""
#
# update record
#
@anvil.server.callable
def update_record():
  search = ""
#
# build full name (do not use)
#
@anvil.server.callable
def build_full_name():
  records = app_tables.contacts.search(full_name_calc=None)
  count = len(records)
  print(f"count is {count}")
  for record in records:
    record['full_name_calc'] = record['first_name'] + " " + record['last_name'] 
    print(f"Built {record['full_name_calc']} from {record['first_name']} and {record['last_name'] }")

#
# safe int
#
# This function handles the "empty string vs None" issue for Number columns
def safe_int(value):
  if value is None:
    return None
  s = str(value).strip()
  # If the string is empty or not a number, return None (blank in Anvil)
  if s == "" or not s.isdigit():
    return None
  return int(s)
#
# run one time import
#
@anvil.server.callable
def run_one_time_import():
  try:
    all_files = app_tables.files.search()
    if len(all_files) == 0:
      return "Error: The 'Files' table is empty."
    file_media = all_files[0]['file'] 

    csv_text = file_media.get_bytes().decode("utf-8")
    csv_file = io.StringIO(csv_text)
    reader = csv.DictReader(csv_file)

    count = 0
    for row in reader:
      try:
        # 1. Date Conversion
        if row.get('date_created'):
          row['date_created'] = datetime.strptime(row['date_created'], "%Y-%m-%d %H:%M:%S.%f")

          # 2. Safety Number Conversions
          # These columns will now accept numbers OR be blank
        row['person_id'] = safe_int(row.get('person_id'))
        row['company_id'] = safe_int(row.get('company_id'))
        row['sequence'] = safe_int(row.get('sequence'))

        # 3. Add the row to contacts
        app_tables.contacts.add_row(**row)
        count += 1

      except Exception as row_error:
        print(f"Skipping row {count} ({row.get('full_name')}): {row_error}")

    return f"Success! {count} contacts have been imported."

  except Exception as e:
    return f"Major Error: {str(e)}"
#
# update home address
#
@anvil.server.callable
def update_home_address(record, address_data):
  # 'record' is the row object, 'address_data' is a dictionary of new values
  if record is not None:
    record.update(**address_data)
    return True
  return False
"""