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