from ._anvil_designer import ContactInfoTemplate
from ..FormUtils import FieldHandler
from ..ButtonAction import ButtonAction

class ContactInfo(ContactInfoTemplate):
  def __init__(self, **properties):
    # 1. Setup Logic and Data
    self.handler = FieldHandler()
    self.current_selected_record = properties.get('record')
    self.last_search_queries = properties.get('search_queries', {})

    self.init_components(**properties)

    # 2. Load the data using 'contact_info' configuration
    if self.current_selected_record:
      self.full_name_box.text = self.current_selected_record['full_name']
      self.handler.load_fields(self, self.current_selected_record, 'contact_info')

    # 3. Initial UI state
    self.save_button.visible = self.reset_button.visible = False

  # --- EVENT HANDLERS ---

  def any_box_change(self, **event_args):
    ButtonAction.handle_change(self)

  def generic_lost_focus(self, **event_args):
    # Links validation to the contact_info field list
    ButtonAction.handle_lost_focus(self, event_args['sender'], 'contact_info')

  def save_button_click(self, **event_args):
    ButtonAction.handle_save(self, 'contact_info')

  def cancel_button_click(self, **event_args):
    ButtonAction.handle_cancel(self)

  def reset_button_click(self, **event_args):
    ButtonAction.handle_reset(self, 'contact_info')