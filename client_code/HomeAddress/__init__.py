from ._anvil_designer import HomeAddressTemplate
from ..FormUtils import FieldHandler
from ..ButtonAction import ButtonAction

class HomeAddress(HomeAddressTemplate):
  def __init__(self, **properties):
    self.handler = FieldHandler()
    self.current_selected_record = properties.get('record')
    self.last_search_queries = properties.get('search_queries', {})

    self.init_components(**properties)

    # 1. Load data and automatically register 'self.boxes' via FormUtils
    if self.current_selected_record:
      self.full_name_box.text = self.current_selected_record['full_name']
      self.handler.load_fields(self, self.current_selected_record, 'home_address')

    self.save_button.visible = False

  def any_box_change(self, **event_args):
    ButtonAction.handle_change(self)

  def generic_lost_focus(self, **event_args):
    ButtonAction.handle_lost_focus(self, event_args['sender'], 'home_address')

  def save_button_click(self, **event_args):
    ButtonAction.handle_save(self, 'home_address')

  def cancel_button_click(self, **event_args):
    ButtonAction.handle_cancel(self)

  def reset_button_click(self, **event_args):
    ButtonAction.handle_reset(self, 'home_address')