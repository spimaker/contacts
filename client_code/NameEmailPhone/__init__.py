from ._anvil_designer import NameEmailPhoneTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables


class NameEmailPhone(NameEmailPhoneTemplate):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    # Any code you write here will run before the form opens.

    # Listen for the custom event coming from the rows
    self.repeating_panel_1.set_event_handler('x-select-record', self.display_record)

  def display_record(self, record, **event_args):
    # This function runs whenever a checkbox is clicked
    self.first_name_box.text = record['first_name']
    self.last_name_box.text = record['last_name']
    self.home_phone_box.text = record['home_phone']
    self.mobile_box.text = record['mobile']
    self.home_email_box.text = record['home_email']
    self.summary_box.visible = True
    self.summary_label.visible = True
    self.summary_box.text = record['summary']

  @handle("search_button", "click")
  def search_button_click(self, **event_args):
    # Search for record
    self.repeating_panel_1.items = anvil.server.call(
      'search_for_record',
      self.first_name_box.text,
      self.last_name_box.text,
      self.home_phone_box.text,
      self.mobile_box.text,
      self.home_email_box.text
    )
      

  @handle("add_update_button", "click")
  def add_update_button_click(self, **event_args):

    # Record does not exist, Add
    result = anvil.server.call('add_record')

    # Record exists, Update
    result = anvil.server.call('update_record')

  @handle("select", "change")
  def select_change(self, **event_args):
    """This method is called when this checkbox is checked or unchecked"""
    pass

  @handle("clear_button", "click")
  def clear_button_click(self, **event_args):
    self.first_name_box.text = ""
    self.last_name_box.text = ""
    self.home_phone_box.text = ""
    self.mobile_box.text = ""
    self.home_email_box.text = ""
    self.summary_box.text = ""
    self.summary_box.visible = False
    self.summary_label.visible = False
    self.repeating_panel_1.items = ""

    