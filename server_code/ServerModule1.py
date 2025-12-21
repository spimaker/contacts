"""
import anvil.tables as tables
from anvil.tables import app_tables
import anvil.server

@anvil.server.callable
def search_for_record(criteria_dict):
  import anvil.tables.query as q
  search_criteria = {}
  for k, v in criteria_dict.items():
    if v and v.strip() != "":
      # Uses 'ilike' for case-insensitive partial matching
      search_criteria[k] = q.ilike(f"%{v}%")

  return app_tables.contacts.search(**search_criteria)

@anvil.server.callable
def add_record(data_dict):
  #Adds a new row using a dictionary of fields.
  return app_tables.contacts.add_row(**data_dict)

@anvil.server.callable
def update_record(record, data_dict):
  #Updates an existing row with a dictionary of changes.
  if record:
    record.update(**data_dict)
    return True
  return False
  """