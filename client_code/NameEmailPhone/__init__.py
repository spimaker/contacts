from ._anvil_designer import NameEmailPhoneTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from ..FormUtils import FieldHandler, FIELD_CONFIG

class NameEmailPhone(NameEmailPhoneTemplate):
  def __init__(self, record=None, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)
    self.handler = FieldHandler()
    self.current_selected_record = record # Store the record passed back
    self.current_checkbox = None
    
    self.repeating_panel_1.set_event_handler('x-select-record', self.display_record)
    
    # If we returned from a sub-form with a record, populate the fields
    if self.current_selected_record:
      # Use the handler to fill the text boxes
      self.handler.load_fields(self, self.current_selected_record, 'main_search')
      # Make sure the summary section is visible
      self.summary_box.text = self.current_selected_record['summary']
      self.summary_box.visible = self.summary_label.visible = True

    # Listen for the custom event from the RepeatingPanel rows
    self.repeating_panel_1.set_event_handler('x-select-record', self.display_record)

  def display_record(self, record, sender_checkbox, **event_args):
    print(f"DEBUG: Main form received signal for {record['last_name']}")
    # Uncheck previous selection
    if self.current_checkbox and self.current_checkbox != sender_checkbox:
      self.current_checkbox.checked = False

    if sender_checkbox.checked:
      self.current_checkbox = sender_checkbox
      self.current_selected_record = record
      # Use handler to fill fields from the 'main_search' list
      self.handler.load_fields(self, self.current_selected_record, 'main_search')
      self.summary_box.text = record['summary']
      self.summary_box.visible = self.summary_label.visible = True
    else:
      self.current_checkbox = None
      self.current_selected_record = None
      self.handler.load_fields(self, None, 'main_search')
      self.summary_box.text = ""
      self.summary_box.visible = self.summary_label.visible = False

  def search_button_click(self, **event_args):
    fields = FIELD_CONFIG['main_search']
    search_data = {f: getattr(self, f"{f}_box").text for f in fields}
  
    # This sends the list of database rows to the RepeatingPanel
    results = anvil.server.call('search_for_record', search_data)

    # --- DEBUG PRINT ---
    print(f"DEBUG: Search sent: {search_data}")
    print(f"DEBUG: Search returned: {len(results)} records")
    # Print this to be 100% sure what is being sent
    print(f"DEBUG: Data being sent to server: {search_data}")
    # -------------------
    
    self.repeating_panel_1.items = results

  def add_update_button_click(self, **event_args):
    fields = FIELD_CONFIG['main_search']
    data = {f: getattr(self, f"{f}_box").text for f in fields}

    if self.current_selected_record:
      anvil.server.call('update_record', self.current_selected_record, data)
      Notification("Record Updated").show()
    else:
      anvil.server.call('add_record', data)
      Notification("Record Added").show()

  def clear_button_click(self, **event_args):
    self.handler.load_fields(self, None, 'main_search')
    self.summary_box.text = ""
    self.summary_box.visible = self.summary_label.visible = False
    self.repeating_panel_1.items = None

  def home_address_button_click(self, **event_args):
    if self.current_selected_record:
      open_form('HomeAddress', record=self.current_selected_record)
    else:
      alert("Please select a record first.")

  def family_button_click(self, **event_args):
    if self.current_selected_record:
      open_form('Family', record=self.current_selected_record)
    else:
      alert("Please select a contact first.")