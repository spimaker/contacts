import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
import re


@anvil.server.callable
def migrate_phone_data_to_raw():
  # Updated to use 'work' instead of 'company'
  phone_cols = ['home_phone', 'mobile', 'fax', 'work_phone']

  # We only want rows where at least one phone field contains a hyphen
  # This is much faster than checking every single row in the database
  records = app_tables.contacts.search(
    q.any_of(
      home_phone=q.ilike('%-%'),
      mobile=q.ilike('%-%'),
      fax=q.ilike('%-%'),
      work_phone=q.ilike('%-%')
    )
  )

  print(f"--- Starting Optimized Migration ---")
  print(f"Found {len(records)} records containing hyphens.")

  update_count = 0
  for row in records:
    updates = {}
    for col in phone_cols:
      current_val = row[col]
      if current_val:
        # Remove everything except digits
        raw_val = re.sub(r"\D", "", str(current_val))
        if raw_val != current_val:
          updates[col] = raw_val

    if updates:
      row.update(**updates)
      update_count += 1
      if update_count % 5 == 0:
        print(f"Progress: {update_count} records cleaned...")

  print(f"--- Migration Complete: {update_count} records updated ---")
  return update_count

@anvil.server.callable
def run_data_migration(test_mode=True):
  all_records = list(app_tables.contacts.search())
  processed_names = set()

  # Counters for the summary report
  stats = {
    'total_processed': 0,
    'merged_count': 0,
    'conflict_count': 0,
    'conflicted_names': []
  }

  for row in all_records:
    name = row['full_name']
    if not name or name in processed_names:
      continue

    matches = list(app_tables.contacts.search(full_name=q.ilike(name)))

    if len(matches) > 1:
      master = matches[0]
      duplicates = matches[1:]

      for dup in duplicates:
        can_merge_fully = True
        updates = {}

        for col in dup.keys():
          if col in ['full_name']: continue 

          m_val = master[col]
          d_val = dup[col]

          if d_val and not m_val:
            updates[col] = d_val
          elif d_val and m_val and str(d_val).strip() != str(m_val).strip():
            can_merge_fully = False
            break

        if can_merge_fully:
          stats['merged_count'] += 1
          if not test_mode:
            if updates: master.update(**updates)
            dup.delete()
        else:
          stats['conflict_count'] += 1
          stats['conflicted_names'].append(name)

    processed_names.add(name)
    stats['total_processed'] += 1

    # Final Report
  print(f"--- MIGRATION REPORT (Test Mode: {test_mode}) ---")
  print(f"Unique Names Scanned: {stats['total_processed']}")
  print(f"Records to be Merged: {stats['merged_count']}")
  print(f"Conflicts Found: {stats['conflict_count']}")

  if stats['conflict_count'] > 25:
    print("ALERT: Over 25 conflicts. Recommend setting up a Conflict Table.")

  for c_name in stats['conflicted_names']:
    print(f"CONFLICT: {c_name}")

  return stats

import anvil.tables.query as q

def search_for_record_dupes(name):
  """
    Finds all records matching a specific name to evaluate for merging.
    Used internally by the migration script.
    """
  # We use list() to ensure we have a static snapshot of the records
  return list(app_tables.contacts.search(full_name=q.ilike(name)))