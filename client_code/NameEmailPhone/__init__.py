from ._anvil_designer import NameEmailPhoneTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

#
# Class NameEmailPhone
#

class NameEmailPhone(NameEmailPhoneTemplate):
  def __init__(self, record=None, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    # Any code you write here will run before the form opens.

    # Listen for the custom event coming from the rows
    self.repeating_panel_1.set_event_handler('x-select-record', self.display_record)
    self.current_checkbox = None
    self.current_selected_record = None

  #  
  # display_record
  #
  
  def display_record(self, record, sender_checkbox, **event_args):
    # This function runs whenever a checkbox is checked or unchecked
    # 1. If there was a previous checkbox, uncheck it
    if self.current_checkbox and self.current_checkbox != sender_checkbox:
      self.current_checkbox.checked = False
    
    if sender_checkbox.checked:
      self.current_checkbox = sender_checkbox
      self.current_selected_record = record
      # Checkbox is checked - load data into parent
      self.first_name_box.text = record['first_name']
      self.last_name_box.text = record['last_name']
      self.home_phone_box.text = record['home_phone']
      self.mobile_box.text = record['mobile']
      self.home_email_box.text = record['home_email']
      self.home_city_box.text = record['home_city']
      self.summary_box.text = record['summary']
      
      self.summary_box.visible = True
      self.summary_label.visible = True
    else:
      self.current_checkbox = None
      self.current_selected_record = None
      # If record IS None (unchecked), clear everything
      self.first_name_box.text = ""
      self.last_name_box.text = ""
      self.home_phone_box.text = ""
      self.mobile_box.text = ""
      self.home_email_box.text = ""
      self.home_city_box.text = ""
      self.summary_box.text = ""
    
      self.summary_box.visible = False
      self.summary_label.visible = False

  #  
  # search_button_click
  #
  @handle("search_button", "click")
  def search_button_click(self, **event_args):
    # Search for record
    self.repeating_panel_1.items = anvil.server.call(
      'search_for_record',
      self.first_name_box.text,
      self.last_name_box.text,
      self.home_phone_box.text,
      self.mobile_box.text,
      self.home_email_box.text,
      self.home_city_box.text
    )
  #  
  # add_update_button_click
  #      

  @handle("add_update_button", "click")
  def add_update_button_click(self, **event_args):

    # Record does not exist, Add
    result = anvil.server.call('add_record')

    # Record exists, Update
    result = anvil.server.call('update_record')

  #  
  # select_change
  #
  
  @handle("select", "change")
  def select_change(self, **event_args):
    """This method is called when this checkbox is checked or unchecked"""
    pass

  #  
  # clear_button_click
  #    

  @handle("clear_button", "click")
  def clear_button_click(self, **event_args):
    self.first_name_box.text = ""
    self.last_name_box.text = ""
    self.home_phone_box.text = ""
    self.mobile_box.text = ""
    self.home_email_box.text = ""
    self.home_city_box.text = ""
    self.summary_box.text = ""
    self.summary_box.visible = False
    self.summary_label.visible = False
    self.repeating_panel_1.items = ""

  #  
  # home_address_button_click
  #
  
  @handle("home_address_button", "click")
  def home_address_button_click(self, **event_args):
    # DEBUG: See what 'self.item' is before opening the form
    print(f"Sending record: {self.item}")
    # Open HomeAddress form
    # Check if we have a record stored from the last checkbox click
    if hasattr(self, 'current_selected_record') and self.current_selected_record:
      open_form('HomeAddress', record=self.current_selected_record)
    else:
      # If no record is selected, warn the user
      alert("Please select a record using the checkbox before clicking Home Address.")    