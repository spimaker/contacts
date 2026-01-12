from ._anvil_designer import NameEmailPhoneTemplate
from ..FormUtils import FieldHandler
import anvil.server

class NameEmailPhone(NameEmailPhoneTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # 1. Standard Wiring (Same as subforms)
    FieldHandler().wire_form(
      self, 
      self.item, 
      'main_search', 
      search_queries=properties.get('search_queries')
    )

  def display_record(self, record, checkbox):
    """Called by ItemTemplates when a checkbox is clicked."""
    if checkbox.checked:
      # Update the 'Passport' so subforms know who we are editing
      self.current_selected_record = record

      # Use the handler to fill the boxes and sync the UI colors
      self.handler.load_fields(self, record, 'main_search')
      self.handler.sync_ui_state(self, record)

      # Optional: Uncheck other boxes if you only want one selected at a time
      # (Logic for that would go here)
    else:
      # Clear the form if the record is deselected
      self.current_selected_record = None
      self.handler.load_fields(self, {}, 'main_search')
      self.handler.sync_ui_state(self, None)