
import anvil.tables as tables
from anvil.tables import app_tables
import anvil.server

#
# search for record
#
@anvil.server.callable
def search_for_record(criteria_dict=None, **kwargs):
  import anvil.tables.query as q

  # If Anvil passes individual arguments (old way), kwargs will catch them.
  # If it passes our new dictionary, criteria_dict will catch it.
  data = criteria_dict if criteria_dict else kwargs

  search_criteria = {}
  for k, v in data.items():
    if v and str(v).strip() != "":
      search_criteria[k] = q.ilike(f"%{v}%")

  return list(app_tables.contacts.search(**search_criteria))
#
# add record
#

@anvil.server.callable
def add_record(data_dict):
  #Adds a new row using a dictionary of fields.
  return app_tables.contacts.add_row(**data_dict)
#
# update record
#

@anvil.server.callable
def update_record(record, data_dict):
  #Updates an existing row with a dictionary of changes.
  if record:
    record.update(**data_dict)
    return True
  return False
#
# search for record by term
#

@anvil.server.callable
def search_for_record_by_term(term):
  # This finds records matching the last name to re-populate the list
  # Adjust 'last_name' if you prefer searching a different column
  return app_tables.your_table_name.search(last_name=q.ilike(f"%{term}%"))

#
# Delete Record
#
@anvil.server.callable
def delete_record(record):
  if record:
    record.delete()
    return True
  return False
  