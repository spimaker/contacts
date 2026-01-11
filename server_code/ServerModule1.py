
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
    Handles all business logic and security for creating a new record.
    Calculates IDs and timestamps on the server side.
    """
  # 1. Capture the exact moment of creation
  data_dict['date_created'] = datetime.now()

  # 2. Set the default contact type
  data_dict['type'] = 'Contact'

  # 3. Calculate IDs based on current database state
  # We fetch only the columns we need to save memory
  all_records = app_tables.contacts.search()

  # Calculate Person ID (Highest + 5)
  existing_ids = [r['person_id'] for r in all_records if r['person_id'] is not None]
  data_dict['person_id'] = (max(existing_ids) + 5) if existing_ids else 5

  # Calculate Sequence (Highest + 1)
  existing_seqs = [r['sequence'] for r in all_records if r['sequence'] is not None]
  data_dict['sequence'] = (max(existing_seqs) + 1) if existing_seqs else 1

  # 4. Perform the write operation
  new_row = app_tables.contacts.add_row(**data_dict)

  # Return the new row so the UI can select it immediately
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
  