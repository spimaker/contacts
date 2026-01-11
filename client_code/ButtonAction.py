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
  def handle_lost_focus(form, sender, config_key):
    """
    Called when a user tabs out of a box. 
    Triggers the UI sync to update colors and buttons.
    """
    # Use sync_ui_state instead of the old format_and_compare
    form.handler.sync_ui_state(form, form.current_selected_record)
  #
  # Handle Save
  #
  @staticmethod
  def handle_save(form, config_key):
    # 1. Collect changed data
    changed_data = form.handler.get_changed_data(form, form.current_selected_record, config_key)

    # 2. If no data was changed, act like Cancel
    if not changed_data:
      open_form('NameEmailPhone', 
                record=form.current_selected_record, 
                search_queries=form.last_search_queries)
      return

    try:
      if form.current_selected_record is None:
        # --- NEW RECORD PATH ---
        # Server returns the brand new row it just created
        target_record = anvil.server.call('add_record', changed_data)
        print(f"DEBUG: Successfully created new record {target_record['person_id']}")
      else:
        # --- UPDATE RECORD PATH ---
        # CRITICAL: We need the server to return the updated row 
        # so target_record has the NEW values
        target_record = anvil.server.call('update_record', form.current_selected_record, changed_data)
        print(f"DEBUG: Successfully updated record {target_record['person_id']}")

      # 3. Return to Main Form with the REFRESHED record
      open_form('NameEmailPhone', 
                record=target_record, 
                search_queries=form.last_search_queries)

    except Exception as e:
      # Note: anvil.alert is correct, or just alert()
      anvil.alert(f"An error occurred while saving: {str(e)}") # Added 'anvil.'
  
  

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