from ._anvil_designer import HomeAddressTemplate
from anvil import *
import anvil.server
from ..FormUtils import FieldHandler

class HomeAddress(HomeAddressTemplate):
  def __init__(self, record=None, **properties):
    self.init_components(**properties)
    self.record = record
    self.handler = FieldHandler()
    self.current_selected_record = self.item

    if self.record:
      self.full_name_box.text = self.record['full_name']
      # Initialize fields using the 'home_address' list from FormUtils
      self.handler.load_fields(self, self.record, 'home_address')
  # 
  # generic lost focus
  #
  def generic_lost_focus(self, **event_args):
    # Highlighting logic managed by handler
    self.handler.sync_ui_state(self, self.record)
  # 
  # save button click
  #
  def save_button_click(self, **event_args):
    # Extract only changed fields
    changes = self.handler.get_changed_data(self)
    if changes:
      anvil.server.call('update_record', self.record, changes)
      Notification("Address Updated").show()

    # Pass the record back to the main form
    open_form('NameEmailPhone', record=self.record)
  # 
  # reset button click
  #
  def reset_button_click(self, **event_args):
    """Reloads the original data and refreshes the UI state."""
    # 1. Re-load the fields from the original record
    self.handler.load_fields(self, self.current_selected_record, 'home_address')
    # 2. Re-sync the UI to clear the red text and hide the Save button
    self.handler.sync_ui_state(self, self.current_selected_record)
  # 
  # cancel button click
  #
  def cancel_button_click(self, **event_args):
    # This just removes the subform from the view. 
    # The main form is still sitting underneath with all its search data!
    self.remove_from_parent()
  
  #
  # jump to another form
  #
  def go_to_work_details_click(self, **event_args):
    """Jump directly to another sub-form for the same record."""
    if self.save_button.visible:
      # Optional: Warn them they have unsaved changes
      if not confirm("You have unsaved changes. Discard them and move to Work Details?"):
        return

    open_form('WorkDetails', record=self.current_selected_record)