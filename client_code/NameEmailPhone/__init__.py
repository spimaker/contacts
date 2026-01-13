from ._anvil_designer import NameEmailPhoneTemplate
from ..FormUtils import FieldHandler
from ..ButtonAction import ButtonAction as BA  # <--- The Missing Piece
import anvil.server

class NameEmailPhone(NameEmailPhoneTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)
    

    # Grab the passenger and the bags from the properties
    passenger = properties.get('record')
    bags = properties.get('search_queries')

    # Hand them to the handler
    FieldHandler().wire_form(self, passenger, 'main_search', search_queries=bags)

    # Connect the buttons to the Brain (BA)
    self.search_button.set_event_handler('click', lambda **e: BA.handle_search(self))
    self.clear_button.set_event_handler('click', lambda **e: BA.handle_clear(self))
    self.delete_button.set_event_handler('click', lambda **e: BA.handle_delete(self))

    if self.current_selected_record is None and bags:
    # We arrived here to "Add New", so show the Save button immediately
      self.handler.toggle_save_button(self, True)

  def display_record(self, record, checkbox):
    """Called by ItemTemplates to load a selected person."""
    if checkbox.checked:
      self.current_selected_record = record
      # Standard handler calls
      self.handler.load_fields(self, record, 'main_search')
      self.handler.sync_ui_state(self, record)
    else:
      self.current_selected_record = None
      self.handler.load_fields(self, {}, 'main_search')
      self.handler.sync_ui_state(self, None)