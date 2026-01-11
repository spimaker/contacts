from anvil import open_form, Notification, confirm
import anvil.server

class ButtonAction:
  @staticmethod
  def handle_change(form):
    """Show action buttons as soon as any text changes."""
    if hasattr(form, 'save_button'):
      form.save_button.visible = True
    if hasattr(form, 'reset_button'):
      form.reset_button.visible = True  # Add this line

  @staticmethod
  def handle_lost_focus(form, box, config_key):
    """Format field and check for differences via the FieldHandler."""
    form.handler.format_and_compare(form, box, config_key)

  @staticmethod
  def handle_save(form, config_key):
    """
        Gathers changed data and calls the server to either 
        add a new record or update an existing one.
        """
    # 1. Collect only the fields that were actually changed (or all if new)
    changed_data = form.handler.get_changed_data(form, form.current_selected_record, config_key)

    if not changed_data:
      # If nothing changed, just act like a cancel
      open_form('NameEmailPhone', 
                record=form.current_selected_record, 
                search_queries=form.last_search_queries)
      return

    try:
      if form.current_selected_record is None:
        # NEW RECORD: IDs, type, and date_created handled by server
        new_row = anvil.server.call('add_record', changed_data)
        form.current_selected_record = new_row
        print(f"DEBUG: Successfully created new record {new_row['person_id']}")
      else:
        # EXISTING RECORD: Only send the delta to the server
        anvil.server.call('update_record', form.current_selected_record, changed_data)
        print(f"DEBUG: Successfully updated record {form.current_selected_record['person_id']}")

        # 3. Return to Main Form with the updated record and original search state
      open_form('NameEmailPhone', 
                record=form.current_selected_record, 
                search_queries=form.last_search_queries)

    except Exception as e:
      anvil.alert(f"An error occurred while saving: {str(e)}")

  @staticmethod
  def handle_cancel(form):
    """Check for unsaved changes before exiting."""
    if hasattr(form, 'save_button') and form.save_button.visible:
      if not confirm("You have unsaved changes. Discard them?"):
        return

    open_form('NameEmailPhone', 
              record=form.current_selected_record, 
              search_queries=form.last_search_queries)

  @staticmethod
  def handle_reset(form, config_key):
    """Reload data from the database and reset UI colors."""
    if form.current_selected_record:
      # 1. Put the DB values back into the boxes
      form.handler.load_fields(form, form.current_selected_record, config_key)
      # 2. Re-evaluate colors and button visibility (this will hide them)
      form.handler.sync_ui_state(form, form.current_selected_record)