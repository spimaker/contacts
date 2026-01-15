import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import re
import datetime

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

@anvil.tables.in_transaction
def _perform_single_merge(master, dup, updates):
  if updates:
    master.update(**updates)
  dup.delete()
  

@anvil.server.callable
def run_pairwise_merge():
  # --- CONFIGURATION ---
  # RESTART_ID is now an integer (no quotes)
  RESTART_ID = 1298932295
  BATCH_SIZE = 250
  # ---------------------

  print(f"--- Restarting at ID: {RESTART_ID} ---")

  # Fetch records >= our restart ID
  # Note: We must pass the ID as an integer for the Number column
  all_rows = list(app_tables.contacts.search(
    tables.order_by("person_id", ascending=True),
    person_id=q.greater_than_or_equal_to(RESTART_ID)
  ))[:BATCH_SIZE]
  records_remaining = len(all_rows)
  print(f"all rows {len(all_rows)}")

  if not all_rows:
    print("No records found at or after this ID.")
    return

  stats = {'scanned': 0, 'deleted': 0}
  record_1 = all_rows[0]

  for i in range(1, len(all_rows)):
    record_2 = all_rows[i]
    stats['scanned'] += 1

    # Safely get IDs and Names
    id_1 = record_1['person_id']
    name_1 = record_1['full_name'] or "No Name"

    id_2 = record_2['person_id']
    name_2 = record_2['full_name'] or "No Name"

    # LOGGING
    records_remaining -= 1
    print(f"[{stats['scanned']}] Compare: {id_1} ({name_1}) vs {id_2} ({name_2}) records remaining {records_remaining}")

    if id_1 == id_2:
      print(f"   MATCH! Discarding previous record: {id_1}")
      try:
        # Discard record_1, and move record_2 into the 'master' position
        record_1.delete()
        stats['deleted'] += 1
        record_1 = record_2
      except Exception as e:
        print(f"   Error deleting {id_1}: {e}")
        # If delete fails, we still move forward to avoid a loop
        record_1 = record_2
    else:
      # IDs are different, move the window forward
      record_1 = record_2

  print(f"--- BATCH END --- Scanned: {stats['scanned']} | Deleted: {stats['deleted']}")
  return stats
  


def search_for_record_dupes(name):
  """
    Finds all records matching a specific name to evaluate for merging.
    Used internally by the migration script.
    """
  # We use list() to ensure we have a static snapshot of the records
  return list(app_tables.contacts.search(full_name=q.ilike(name)))

@anvil.server.callable
def audit_by_name():
  # Fetch all records sorted by name
  # Note: We pull the whole table to ensure neighbors are truly alphabetical
  all_rows = list(app_tables.contacts.search(
    tables.order_by("full_name", ascending=True)
  ))

  print(f"--- STARTING NAME AUDIT ({len(all_rows)} records) ---")

  match_count = 0

  if len(all_rows) < 2:
    print("Not enough records to compare.")
    return

  # Sliding window comparison
  for i in range(len(all_rows) - 1):
    row_1 = all_rows[i]
    row_2 = all_rows[i+1]

    # Get values and handle potential None types
    name_1 = str(row_1['full_name'] or "").strip()
    name_2 = str(row_2['full_name'] or "").strip()

    # We only care about matches if the name isn't empty
    if name_1 and name_1 == name_2:
      match_count += 1
      id_1 = row_1['person_id']
      id_2 = row_2['person_id']

      # Print both matches on a single line as requested
      print(f"MATCH: '{name_1}' | Record 1 ID: {id_1} | Record 2 ID: {id_2}")

  print(f"--- AUDIT COMPLETE --- Total name matches found: {match_count}")
  return match_count

@anvil.server.callable
def dematch_individual_records(id):
  val = int(id)

  return app_tables.contacts.get(person_id=val)


@anvil.server.callable
def dematch_and_delete(survivor_pid, updated_data, duplicate_pid):
  # 1. Get both records
  survivor = app_tables.contacts.get(person_id=survivor_pid)
  duplicate = app_tables.contacts.get(person_id=duplicate_pid)

  if survivor and duplicate:
    # 2. Update the survivor with the screen data
    survivor.update(**updated_data)

    # 3. Delete the duplicate
    duplicate.delete()
    return True

  return False

@anvil.server.callable
def trigger_resequencing():
  # This server function is allowed to launch background tasks
  anvil.server.launch_background_task('resequence_all_records_task')
  return "Background task started from the server."

@anvil.server.background_task
def resequence_all_records_task():
  print("Background Task: Starting re-sequencing...")

  # 1. Grab all records
  all_records = app_tables.contacts.search(tables.order_by("person_id", ascending=True))
  counter = 1000
  with tables.batch_update:
    for row in all_records:
      row['sequence'] = counter
      counter += 1
  print("Background Task Complete!")

@anvil.server.callable
def repair_sequence_step(start_index, current_seq):
  # Get the search results directly
  all_records = app_tables.contacts.search(tables.order_by("person_id", ascending=True))

  processed_count = 0
  records_to_process = 50

  # NO batch_update context here - it's likely part of the conflict
  for i, row in enumerate(all_records):
    if i < start_index:
      continue

      # USE .update() instead of square brackets
      # This is the "Safe Mode" for Anvil database writes
    row.update(sequence=current_seq)

    current_seq += 1
    processed_count += 1

    if processed_count >= records_to_process:
      break

  if processed_count == 0:
    return None 

  return {"next_index": start_index + processed_count, "next_sequence": current_seq}