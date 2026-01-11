
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from datetime import datetime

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
  """
    Creates a new contact.
    Calculates the next person_id and returns the new row.
    """
  # 1. Get the current highest person_id to increment it
  # (Assuming you store person_id as a number)
  all_contacts = app_tables.contacts.search()
  max_id = 0
  if len(all_contacts) > 0:
    max_id = max([r['person_id'] or 0 for r in all_contacts])

    # 2. Add the row with metadata
  new_row = app_tables.contacts.add_row(
    person_id=max_id + 1,
    date_created=datetime.now(),
    type='Contact', # Useful if you mix record types
    **data_dict
  )

  print(f"SERVER: Created record {new_row['person_id']}")

  # 3. RETURN the row so the UI can 'auto-select' it
  return new_row


#
# update record
#
@anvil.server.callable
def update_record(record, data_dict):
  """
    Updates an existing record. 
    'record' should be the live row object from the Data Table.
    """
  if record is not None and record.exists():
    record.update(**data_dict)
    return record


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
  