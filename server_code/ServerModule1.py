import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from datetime import datetime

@anvil.server.callable
def search_for_record(criteria_dict=None, **kwargs):
  data = criteria_dict if criteria_dict else kwargs
  search_criteria = {}
  for k, v in data.items():
    if v and str(v).strip() != "":
      search_criteria[k] = q.ilike(f"%{v}%")
  #return list(app_tables.contacts.search(**search_criteria))
  print(f"DEBUG SERVER: Searching with {search_criteria}") # <--- ADD THIS
  results = list(app_tables.contacts.search(**search_criteria))
  print(f"DEBUG SERVER: Found {len(results)} records")   # <--- ADD THIS
  return results

@anvil.server.callable("search_people") # Changed name to match ButtonAction
def search_people(criteria_dict):
  search_criteria = {}
  for k, v in criteria_dict.items():
    if v and str(v).strip() != "":
      search_criteria[k] = q.ilike(f"%{v}%")

    # Using your actual table name: app_tables.contacts
  return list(app_tables.contacts.search(**search_criteria))

@anvil.server.callable
def get_all_exact_matches(first, last):
  """Returns a list of all records matching these exact names.
     Safe even if there are 0, 1, or 100 matches."""
  return list(app_tables.contacts.search(
    first_name=q.ilike(first), 
    last_name=q.ilike(last)
  ))

  
@anvil.server.callable
def add_record(data_dict):
  # Optimized ID calculation
  all_contacts = app_tables.contacts.search()
  max_id = max([r['person_id'] or 0 for r in all_contacts]) if len(all_contacts) > 0 else 0

  new_row = app_tables.contacts.add_row(
    person_id=max_id + 5, # Using +5 as per your previous logic
    date_created=datetime.now(),
    type='Contact',
    **data_dict
  )
  return new_row

@anvil.server.callable
def update_record(record, data_dict):
  """
    Updates an existing record. 
    Using a try-block is the safest way to handle LiveObjectProxies on the server.
    """
  try:
    if record:
      record.update(**data_dict)
      return record
  except Exception as e:
    raise Exception(f"Server Update Failed: {str(e)}")

@anvil.server.callable
def delete_record(record):
  try:
    if record:
      record.delete()
      return True
  except:
    return False
  return False