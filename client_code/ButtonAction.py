import anvil.server
import anvil
from anvil import open_form

class ButtonAction:
  @staticmethod
  def handle_change(form):
    form.handler.sync_ui_state(form, form.current_selected_record)

  @staticmethod
  def handle_search(form):
    
    # This creates a dictionary like {'first_name': 'Marge'}
    search_criteria = {box.tag: box.text for box in form.boxes if box.text}

    # This calls the renamed server function
    results = anvil.server.call('search_people', search_criteria)

    # Display results
    form.repeating_panel_1.items = results
    form.last_search_queries = search_criteria

  @staticmethod
  def handle_clear(form):
    # 1. Wipe the visual boxes (Optional, as open_form will reset the UI)
    for box in form.boxes:
      box.text = ""
      box.foreground = "black"

    # 2. Clear the duplicates list
    form.repeating_panel_1.items = []

    # 3. CRITICAL: Reset the internal Passenger
    form.current_selected_record = None

    # 4. CRITICAL: Re-open the form with EMPTY Bags
    # This forces the app to forget the previous "John Smith" search entirely
    from anvil import open_form
    open_form('NameEmailPhone', record=None, search_queries={})

  
  @staticmethod
  def handle_nav(form, destination_form_name):
    # Only navigate if we actually have a person selected
    if hasattr(form, 'current_selected_record') and form.current_selected_record:
      open_form(destination_form_name, 
                record=form.current_selected_record,
                search_queries=getattr(form, 'last_search_queries', {}))
    else:
      anvil.alert("Please select a record from the list before navigating.")
  
  @staticmethod
  def handle_save(form, config_key):
    # 1. Capture the "Bags" (Search Queries) and "Passenger" (Record)
    queries = {box.tag: box.text for box in form.boxes if box.text}
    record = getattr(form, 'current_selected_record', None)
    changes = form.handler.get_changed_data(form, record, config_key)

    # We only update full_name_calc if first_name or last_name are being changed
    if 'first_name' in changes or 'last_name' in changes:
      # Pull from 'changes' first, fall back to the existing 'record' data if not changing both
      f = changes.get('first_name', record['first_name'] if record else '').strip()
      l = changes.get('last_name', record['last_name'] if record else '').strip()
      changes['full_name_calc'] = f"{f} {l}".strip()

    # 2. Exit early if nothing changed
    if not changes and record:
      open_form('NameEmailPhone', record=record, search_queries=queries)
      return

    try:
      # --- PATH A: UPDATE EXISTING ---
      if record is not None:
        record = anvil.server.call('update_record', record, changes)
        # Use the direct 'notify' call instead of 'anvil.notify'
        anvil.alert(message="Changes saved successfully", title="Updated")

      # --- PATH B: NEW RECORD (Includes Duplicate Check) ---
      else:
        fname = (changes.get('first_name') or queries.get('first_name', '')).strip()
        lname = (changes.get('last_name') or queries.get('last_name', '')).strip()

        # Check if the list on the form already has items (meaning we already warned the user)
        panel_has_items = len(getattr(form.repeating_panel_1, 'items', []) or []) > 0

        if fname and lname and not panel_has_items:
          # Check for duplicates on the server
          duplicates = anvil.server.call('get_all_exact_matches', fname, lname)

          if duplicates:
            # INTERVENTION: Redirect to search form to show the clones
            open_form('NameEmailPhone', record=None, search_queries=queries)
            new_form = anvil.get_open_form()
            new_form.repeating_panel_1.items = duplicates

            # Force Save button to stay visible for the "Force Save" option
            new_form.handler.toggle_save_button(new_form, True)

            anvil.alert(f"DUPLICATE RECORDS FOUND: {len(duplicates)} matching '{fname} {lname}'. "
                        "Select one from the list, or click 'Save' again to create a new record anyway.")
            return # Stop here! Wait for user's next move.

        # --- THE ACTUAL SAVE ---
        # This part is reached ONLY if:
        # 1. No duplicates were found OR
        # 2. The user clicked Save again while duplicates were already showing.
        record = anvil.server.call('add_record', changes)
        anvil.alert(f"New record created for {fname} {lname}.")

      # 3. RETURN TRIP: Landing back on the form with the new/updated record
      open_form('NameEmailPhone', record=record, search_queries=queries)

    except Exception as e:
      anvil.alert(f"Save failed: {str(e)}")
      
      
  
  @staticmethod
  def handle_delete(form):
    record = getattr(form, 'current_selected_record', None)
    if not record:
      anvil.alert("No record selected to delete.")
      return

    # 1. Ask for confirmation
    if anvil.confirm("Are you sure you want to delete this record?"):
      try:
        # 2. Call the server
        anvil.server.call('delete_record', record)

        # 3. Clear the UI
        ButtonAction.handle_clear(form)
        anvil.alert("Record deleted.")
      except Exception as e:
        anvil.alert(f"Delete failed: {str(e)}")

  @staticmethod
  def handle_cancel(form):
    open_form('NameEmailPhone', record=form.current_selected_record, search_queries=form.last_search_queries)

  @staticmethod
  def handle_change(form):
    """Called by any_box_change in the Form."""
    form.handler.sync_ui_state(form, form.current_selected_record)

  @staticmethod
  def handle_lost_focus(form, sender, config_key):
    """Called by lost_focus events in the Form."""
    # We redirect this to handle_change because the logic is identical
    ButtonAction.handle_change(form)