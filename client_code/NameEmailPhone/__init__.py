from ._anvil_designer import NameEmailPhoneTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from ..FormUtils import FieldHandler, FIELD_CONFIG
from ..HomeAddress import HomeAddress
import re

class NameEmailPhone(NameEmailPhoneTemplate):
  def __init__(self, record=None, **properties):
    #
    # One time data edits - run once and then comment them out
    #
    # anvil.server.call('migrate_phone_data_to_raw')
    #
    # End of data edits
    #
    
    # Check if we were passed a record (e.g., returning from HomeAddress)
    if self.item:
      self.current_selected_record = self.item
      # Re-populate the main fields
      self.handler.load_fields(self, self.current_selected_record, 'name_email_phone')
      # Ensure the sub-form panel stays visible
      self.sub_form_panel.visible = True
    else:
      self.current_selected_record = None
      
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
#
# display record
#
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
  #
  # search button click
  #
  def search_button_click(self, **event_args):
    fields = FIELD_CONFIG['main_search']
    search_data = {}
  
    for f in fields:
      val = getattr(self, f"{f}_box").text
      # If searching a phone field, strip it to raw digits first!
      if any(k in f.lower() for k in self.handler.phone_keywords) and val:
        val = re.sub(r"\D", "", val)
      search_data[f] = val
  
    if not any(v.strip() for v in search_data.values() if v):
      alert("Please enter at least one search criteria.")
      return
  
    results = anvil.server.call('search_for_record', search_data)
    self.repeating_panel_1.items = results
#
# add update button click
#
  def add_update_button_click(self, **event_args):
    fields = FIELD_CONFIG['main_search']
    data = {f: getattr(self, f"{f}_box").text for f in fields}

    if self.current_selected_record:
      anvil.server.call('update_record', self.current_selected_record, data)
      Notification("Record Updated").show()
    else:
      anvil.server.call('add_record', data)
      Notification("Record Added").show()
#
# clear button click
#
  def clear_button_click(self, **event_args):
    # 1. Clear all text boxes using the handler logic
    # Passing 'None' tells the handler to set all .text properties to ""
    self.handler.load_fields(self, None, 'main_search')

    # 2. Reset the internal record tracking
    self.current_selected_record = None

    # 3. Uncheck the global checkbox tracker if it exists
    if self.current_checkbox:
      self.current_checkbox.checked = False
      self.current_checkbox = None    
    
    # 5. Hide the summary section
    self.summary_box.text = ""
    self.summary_box.visible = False
    self.summary_label.visible = False
    self.repeating_panel_1.items = None
#
# home address buttom click
#
  def home_address_button_click(self, **event_args):
    if self.current_selected_record:
      open_form('HomeAddress', record=self.current_selected_record)
    else:
      alert("Please select a record first.")
#
# family button click
#
  def family_button_click(self, **event_args):
    if self.current_selected_record:
      open_form('Family', record=self.current_selected_record)
    else:
      alert("Please select a contact first.")
#
# btn home address click
#
  def btn_home_address_click(self, **event_args):
    # Instead of open_form, we just inject the subform
    self.subform_container.clear()
    self.subform_container.add_component(HomeAddress(item=self.current_selected_record))
    self.subform_container.visible = True