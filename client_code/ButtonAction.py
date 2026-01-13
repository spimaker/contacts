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
    for box in form.boxes:
      box.text = ""
      box.foreground = "black"
    form.repeating_panel_1.items = []
    if hasattr(form, 'save_button'):
      form.save_button.visible = False
  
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
    queries = getattr(form, 'last_search_queries', {})
    record = form.current_selected_record
    changes = form.handler.get_changed_data(form, record, config_key)

    if not changes: return

    try:
      # PATH A: We are updating an existing person
      if record is not None:
        record = anvil.server.call('update_record', record, changes)

        # PATH B: We are adding a NEW person
      else:
        # 1. Check for "John Smith" duplicates first
        # We grab name info from the changes or the boxes
        fname = changes.get('first_name') or getattr(form.first_name_box, 'text', '')
        lname = changes.get('last_name') or getattr(form.last_name_box, 'text', '')

        if fname and lname:
          existing = anvil.server.call('search_people', {'first_name': fname, 'last_name': lname})

          if existing:
            # Duplicate found! Let the user decide.
            msg = f"Found {len(existing)} records for {fname} {lname}. Use existing instead of creating new?"
            if anvil.confirm(msg):
              # Use the first match found
              record = existing[0]
              # Sync the UI to this existing person
              form.handler.load_fields(form, record, config_key)
              anvil.alert(f"Switched to existing record for {fname} {lname}.")
              return 

            # 2. If no duplicate or user wants a new one, Add it
        record = anvil.server.call('add_record', changes)
        anvil.alert("New record created successfully.")

        # Return trip with the record (Passenger) and search terms (Bags)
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