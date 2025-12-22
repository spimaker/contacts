from ._anvil_designer import HomeAddressTemplate
from anvil import *
import anvil.server
from ..FormUtils import FieldHandler

class HomeAddress(HomeAddressTemplate):
  def __init__(self, **properties):
    # Capture state from properties
    self.record = properties.get('record')
    self.search_term = properties.get('search_term', "")
    self.init_components(**properties)
    self.handler = FieldHandler()

    if self.record:
      # If you have a full_name_box that isn't in the auto-config:
      if hasattr(self, 'full_name_box'):
        self.full_name_box.text = self.record['first_name'] + " " + self.record['last_name']
      self.handler.load_fields(self, self.record, 'home_address')

  #
  # generic lost focus
  #
  def generic_lost_focus(self, **event_args):
    self.handler.sync_ui_state(self, self.record)

  #
  # save button click
  #
  def save_button_click(self, **event_args):
    changes = self.handler.get_changed_data(self)
    if changes:
      anvil.server.call('update_record', self.record, changes)
      Notification("Address Updated").show()
    open_form('NameEmailPhone', record=self.record, search_term=self.search_term)

  #
  # reset button click
  #
  def reset_button_click(self, **event_args):
    self.handler.load_fields(self, self.record, 'home_address')
    self.handler.sync_ui_state(self, self.record)

  #
  # cancel button click
  #
  def cancel_button_click(self, **event_args):
    open_form('NameEmailPhone', record=self.record, search_term=self.search_term)