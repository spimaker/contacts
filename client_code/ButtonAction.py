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
    """Save changes and return to the main form."""
    changes = form.handler.get_changed_data(form)
    if changes and form.current_selected_record:
      anvil.server.call('update_record', form.current_selected_record, changes)
      Notification(f"{config_key.replace('_', ' ').title()} Updated").show()

    open_form('NameEmailPhone', 
              record=form.current_selected_record, 
              search_queries=form.last_search_queries)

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