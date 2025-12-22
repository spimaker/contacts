from ._anvil_designer import ContactInfoTemplate
from anvil import *
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.server
from ..FormUtils import FieldHandler


class ContactInfo(ContactInfoTemplate):
  def __init__(self, **properties):
    self.record = properties.get("record")
    self.search_queries = properties.get("search_queries", {})
    self.init_components(**properties)
    self.handler = FieldHandler()

    if self.record:
      # Set the non-editable display field at the top
      # We use the record data directly since it's not in the 'contact_info' config
      self.full_name_box.text = self.record["full_name"]

      # Load fields for contact_info field group
      self.handler.load_fields(self, self.record, "contact_info")

  #
  # generic lost focus
  #
  def generic_lost_focus(self, **event_args):
    """Triggers the red-text highlighting when the user clicks out of a box."""
    self.handler.sync_ui_state(self, self.record)

  #
  # cancel button click
  #
  def cancel_button_click(self, **event_args):
    """Checks for unsaved changes before returning to the main form."""

    # If the save button is visible, it means the form is 'dirty' (has red text)
    if self.save_button.visible:
      user_choice = confirm(
        "You have unsaved changes. Are you sure you want to discard them?"
      )
      if not user_choice:
        return  # User clicked 'Cancel' on the popup, so stay on this form

    # Pass the full dictionary back
    open_form("NameEmailPhone", record=self.record, search_queries=self.search_queries)

  #
  # save button click
  #
  def save_button_click(self, **event_args):
    changes = self.handler.get_changed_data(self)
    if changes:
      anvil.server.call("update_record", self.record, changes)
      Notification("Contacts updated").show()
    open_form("NameEmailPhone", record=self.record, search_queries=self.search_queries)

  #
  # reset button click
  #
  def reset_button_click(self, **event_args):
    self.handler.load_fields(self, self.record, "contact_info")
    self.handler.sync_ui_state(self, self.record)

  #
  # change text box
  #
  def change_text_box(self, **event_args):
    self.handler.sync_ui_state(self, self.record)

