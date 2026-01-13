import anvil.server

print("--- STARTING HOBBY-TIER REPAIR ---")
idx = 0
seq = 1000

while idx is not None:
  print(f"Processing records {idx} to {idx + 50}...")
  result = anvil.server.call('repair_sequence_step', idx, seq)

  if result is None:
    print("--- SUCCESS: ALL RECORDS REPAIRED ---")
    idx = None # This breaks the loop
  else:
    idx = result['next_index']
    seq = result['next_sequence']

print("Process finished. Check your Data Table now!")