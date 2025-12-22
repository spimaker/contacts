from ._anvil_designer import NameEmailPhoneTemplate
from anvil import *
import anvil.server
from ..FormUtils import FieldHandler, FIELD_CONFIG
import re

class NameEmailPhone(NameEmailPhoneTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)
    self.handler = FieldHandler()

    # 1. Capture incoming record and search state
    self.current_selected_record = properties.get('record')
    passed_search = properties.get('search_term', "")
    self.current_checkbox = None

    self.repeating_panel_1.set_event_handler('x-select-record', self.display_record)

    # 2. If returning from sub-form, restore UI
    if self.current_selected_record:
      self.handler.load_fields(self, self.current_selected_record, 'main_search')
      self.summary_box.text = self.current_selected_record['summary']
      self.summary_box.visible = self.summary_label.visible = True

      if passed_search:
        # Logic to re-populate search list
        results = anvil.server.call('search_for_record_by_term', passed_search)
        self.repeating_panel_1.items = results

  #
  # display record
  #
  def display_record(self, record, sender_checkbox, **event_args):
    if self.current_checkbox and self.current_checkbox != sender_checkbox:
      self.current_checkbox.checked = False

    if sender_checkbox.checked:
      self.current_checkbox = sender_checkbox
      self.current_selected_record = record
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
      if any(k in f.lower() for k in self.handler.phone_keywords) and val:
        val = re.sub(r"\D", "", val)
      search_data[f] = val

    if not any(v.strip() for v in search_data.values() if v):
      alert("Please enter at least one search criteria.")
      return

    results = anvil.server.call('search_for_record', search_data)
    self.repeating_panel_1.items = results

  #
  # home address button click
  #
  def home_address_button_click(self, **event_args):
    if self.current_selected_record:
      # Get the current main search term to pass it along
      # (Adjust this if you want to pass the whole search_data dict instead)
      current_term = getattr(self, "last_name_box").text 
      open_form('HomeAddress', record=self.current_selected_record, search_term=current_term)
    else:
      alert("Please select a record first.")

  #
  # clear button click
  #
  def clear_button_click(self, **event_args):
    self.handler.load_fields(self, None, 'main_search')
    self.current_selected_record = None
    if self.current_checkbox:
      self.current_checkbox.checked = False
      self.current_checkbox = None    
    self.summary_box.text = ""
    self.summary_box.visible = self.summary_label.visible = False
    self.repeating_panel_1.items = None