import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import re



@anvil.server.callable
def run_data_migration(test_mode=True):
  # Fetch all rows
  all_rows = list(app_tables.contacts.search())

  processed_names = set()
  stats = {'total': 0, 'merged': 0, 'conflicts': 0, 'conflict_list': []}

  print(f"--- STARTING MIGRATION (Test Mode: {test_mode}) ---")

  for i, row in enumerate(all_rows):
    # 1. Ensure 'name' is a plain string. 
    # We use str() and strip() to guarantee it's not a list or object.
    raw_val = row['full_name']
    if raw_val is None: continue

    name = str(raw_val).strip()

    if not name or name in processed_names:
      continue

    if i % 25 == 0:
      print(f"[{i}/{len(all_rows)}] Checking: {name}")

      # 2. THE FIX: Ensure we are passing a STRING to ilike.
      # We also wrap the search in a try/except to catch exactly where it fails.
    try:
      matches = list(app_tables.contacts.search(full_name=q.ilike(name)))
    except Exception as e:
      print(f"CRASH on search for: {name} (Type: {type(name)})")
      print(f"Error: {e}")
      continue

    if len(matches) > 1:
      master = matches[0]
      duplicates = matches[1:]

      for dup in duplicates:
        can_merge = True
        updates = {}

        # 3. Use the dict(row) approach to compare values safely
        master_dict = dict(master)
        dup_dict = dict(dup)

        for col in dup_dict:
          if col in ['full_name', 'person_id', 'date_created']: continue

          m_val = master_dict.get(col)
          d_val = dup_dict.get(col)

          if d_val and not m_val:
            updates[col] = d_val
          elif d_val and m_val:
            if str(d_val).strip() != str(m_val).strip():
              can_merge = False
              break

        if can_merge:
          stats['merged'] += 1
          if not test_mode:
            if updates: master.update(**updates)
            dup.delete()
        else:
          stats['conflicts'] += 1
          if name not in stats['conflict_list']:
            stats['conflict_list'].append(name)

    processed_names.add(name)
    stats['total'] += 1

  print(f"--- MIGRATION COMPLETE ---")
  return stats



def search_for_record_dupes(name):
  """
    Finds all records matching a specific name to evaluate for merging.
    Used internally by the migration script.
    """
  # We use list() to ensure we have a static snapshot of the records
  return list(app_tables.contacts.search(full_name=q.ilike(name)))