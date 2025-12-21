from ._anvil_designer import HomeAddressTemplate
from anvil import *
import anvil.server
from ..FormUtils import FieldHandler

class HomeAddress(HomeAddressTemplate):
  def __init__(self, record=None, **properties):
    self.init_components(**properties)
    self.record = record
    self.handler = FieldHandler()

    if self.record:
      self.full_name_box.text = self.record['full_name']
      # Initialize fields using the 'home_address' list from FormUtils
      self.handler.load_fields(self, self.record, 'home_address')

  def generic_lost_focus(self, **event_args):
    # Highlighting logic managed by handler
    self.handler.sync_ui_state(self, self.record)

  def save_button_click(self, **event_args):
    # Extract only changed fields
    changes = self.handler.get_changed_data(self)
    if changes:
      anvil.server.call('update_record', self.record, changes)
      Notification("Address Updated").show()

    # Pass the record back to the main form
    open_form('NameEmailPhone', record=self.record)