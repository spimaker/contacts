from ._anvil_designer import NameEmailPhoneTemplate
from ..FormUtils import FieldHandler
from ..ButtonAction import ButtonAction as BA  # <--- The Missing Piece
import anvil.server

class NameEmailPhone(NameEmailPhoneTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # 1. Wire the form
    FieldHandler().wire_form(self, self.item, 'main_search', 
                             search_queries=properties.get('search_queries'))

    # 2. Simple Button Mapping
    self.search_button.set_event_handler('click', lambda **e: BA.handle_search(self))
    self.clear_button.set_event_handler('click', lambda **e: BA.handle_clear(self))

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