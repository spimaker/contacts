from ._anvil_designer import FamilyTemplate
from anvil import *
import anvil.server
from ..FormUtils import FieldHandler

class Family(FamilyTemplate):
  def __init__(self, record=None, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)
    self.record = record
    self.handler = FieldHandler()

    if self.record:
      # Display the name of the person we are editing
      self.full_name_label.text = f"Family for: {self.record['full_name']}"

      # Use the 'family' list from FIELD_CONFIG in FormUtils
      # This automatically finds spouse_box, partner_box, etc.
      self.handler.load_fields(self, self.record, 'family')

  def generic_lost_focus(self, **event_args):
    """Called by every text box when the user clicks away."""
    # This will turn changed text red and show the save button
    self.handler.sync_ui_state(self, self.record)

  def save_button_click(self, **event_args):
    """Saves only the modified fields and returns to the main form."""
    changes = self.handler.get_changed_data(self)
    if changes:
      anvil.server.call('update_record', self.record, changes)
      Notification("Family records updated").show()

      # Return to the main view
    open_form('NameEmailPhone')

  def cancel_button_click(self, **event_args):
    """Return without saving."""
    open_form('NameEmailPhone')