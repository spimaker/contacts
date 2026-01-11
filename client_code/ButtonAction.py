from anvil import open_form, Notification, confirm
import anvil.server

class ButtonAction:

  #
  # Handle Change
  #
  
  @staticmethod
  def handle_change(form):
    """Show action buttons as soon as any text changes."""
    if hasattr(form, 'save_button'):
      form.save_button.visible = True
    if hasattr(form, 'reset_button'):
      form.reset_button.visible = True  # Add this line

  #
  # Handle Lost Focus
  #

  @staticmethod
  def handle_lost_focus(form, box, config_key):
    """Format field and check for differences via the FieldHandler."""
    form.handler.format_and_compare(form, box, config_key)

  #
  # Handle Save
  #

  
  @staticmethod
  def handle_save(form, config_key):
    """
    Gathers changed data and calls the server to either 
    add a new record or update an existing one.
    Ensures the record is passed back to the main form to 'auto-select' it.
    """
    # 1. Collect only the fields that were actually changed (or all if new)
    changed_data = form.handler.get_changed_data(form, form.current_selected_record, config_key)

    # 2. If no data was changed/entered, just return home (act like Cancel)
    if not changed_data:
      open_form('NameEmailPhone', 
                record=form.current_selected_record, 
                search_queries=form.last_search_queries)
      return

    try:
      # Use a local variable to track which record we are returning with
      target_record = None

      if form.current_selected_record is None:
        # --- NEW RECORD PATH ---
        # Server handles: type='Contact', date_created=now, person_id+5, sequence+1
        new_row = anvil.server.call('add_record', changed_data)
        target_record = new_row
        print(f"DEBUG: Successfully created new record {new_row['person_id']}")
      else:
        # --- UPDATE RECORD PATH ---
        # Only send the changed fields to the server
        anvil.server.call('update_record', form.current_selected_record, changed_data)
        target_record = form.current_selected_record
        print(f"DEBUG: Successfully updated record {target_record['person_id']}")

        # 3. Return to Main Form
        # Passing 'target_record' here ensures NameEmailPhone treats it as "Selected"
      open_form('NameEmailPhone', 
                record=target_record, 
                search_queries=form.last_search_queries)

    except Exception as e:
      anvil.alert(f"An error occurred while saving: {str(e)}")

  #
  # Handle Cancel
  #
  
  @staticmethod
  def handle_cancel(form):
    """Check for unsaved changes before exiting."""
    if hasattr(form, 'save_button') and form.save_button.visible:
      if not confirm("You have unsaved changes. Discard them?"):
        return

    open_form('NameEmailPhone', 
              record=form.current_selected_record, 
              search_queries=form.last_search_queries)

  #
  # Handle Reset
  #
  
  @staticmethod
  def handle_reset(form, config_key):
    """Reload data from the database and reset UI colors."""
    if form.current_selected_record:
      # 1. Put the DB values back into the boxes
      form.handler.load_fields(form, form.current_selected_record, config_key)
      # 2. Re-evaluate colors and button visibility (this will hide them)
      form.handler.sync_ui_state(form, form.current_selected_record)