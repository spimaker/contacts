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
    from anvil import open_form
    # Only navigate if we actually have a person selected
    if hasattr(form, 'current_selected_record') and form.current_selected_record:
      open_form(destination_form_name, 
                record=form.current_selected_record,
                search_queries=getattr(form, 'last_search_queries', {}))
    else:
      import anvil
      anvil.alert("Please select a record from the list before navigating.")

  
  @staticmethod
  def handle_save(form, config_key):
    # 1. Grab changes
    changes = form.handler.get_changed_data(form, form.current_selected_record, config_key)

    # 2. Early exit if nothing to do
    if not changes:
      open_form('NameEmailPhone', record=form.current_selected_record, search_queries=form.last_search_queries)
      return

    try:
      # 3. Decide: Add or Update
      if form.current_selected_record is None:
        new_rec = anvil.server.call('add_record', changes)
        form.current_selected_record = new_rec
      else:
        updated_rec = anvil.server.call('update_record', form.current_selected_record, changes)
        form.current_selected_record = updated_rec

        # 4. Refresh page (Happens for both paths)
      open_form('NameEmailPhone', 
                record=form.current_selected_record, 
                search_queries=form.last_search_queries)

    except Exception as e:
      anvil.alert(f"Save failed: {str(e)}")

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