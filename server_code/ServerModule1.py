import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from datetime import datetime
import pytz # This library handles timezone logic

@anvil.server.callable
def search_for_record(criteria_dict=None, **kwargs):
  data = criteria_dict if criteria_dict else kwargs
  search_criteria = {}
  for k, v in data.items():
    if v and str(v).strip() != "":
      search_criteria[k] = q.ilike(f"%{v}%")

  print(f"DEBUG SERVER: Searching with {search_criteria}") 
  # ADDED: tables.order_by here
  results = list(app_tables.contacts.search(
    tables.order_by("sequence", ascending=False), 
    **search_criteria
  ))
  print(f"DEBUG SERVER: Found {len(results)} records")   
  return results

@anvil.server.callable("search_people")
def search_people(criteria_dict):
  search_criteria = {}
  for k, v in criteria_dict.items():
    if v and str(v).strip() != "":
      search_criteria[k] = q.ilike(f"%{v}%")

    # ADDED: tables.order_by here
  return list(app_tables.contacts.search(
    tables.order_by("sequence", ascending=False), 
    **search_criteria
  ))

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
  # 1. Set up the Pacific Timezone
  pacific_tz = pytz.timezone('US/Pacific')
  now_pacific = datetime.now(pacific_tz)

  # 2. Find the highest current sequence number
  latest_rows = app_tables.contacts.search(
    tables.order_by("sequence", ascending=False)
  )
  last_record = latest_rows[0] if len(latest_rows) > 0 else None
  next_seq = (last_record['sequence'] + 1) if last_record and last_record['sequence'] else 1000

  # 3. Create the row with the localized timestamp
  new_row = app_tables.contacts.add_row(
    date_created=now_pacific, # Now accurately Pacific Time
    sequence=next_seq,
    type='Contact',
    **data_dict
  )
  return new_row

@anvil.server.callable
def update_record(record, data_dict):
  # This only updates the specific record passed in
  if record and data_dict:
    record.update(**data_dict)
  return record

@anvil.server.callable
def delete_record(record):
  try:
    if record:
      record.delete()
      return True
  except:
    return False
  return False