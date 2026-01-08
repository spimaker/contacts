from ._anvil_designer import NameEmailPhoneTemplate
from anvil import *
import anvil.server
from ..FormUtils import FieldHandler, FIELD_CONFIG
import re

# 1. ADD THESE IMPORTS HERE (at the top level)
from .ItemTemplatePC import ItemTemplatePC
from .ItemTemplateMobile import ItemTemplateMobile
# Ensure the 'responsive' module is also imported
from responsive import responsive as res

class NameEmailPhone(NameEmailPhoneTemplate):
  def __init__(self, **properties):

    #
    # Conversion Runs - One Time - Comment after completing
    #
    # This 'call' waits for the server to finish and returns the 'stats' dict
    # results = anvil.server.call('audit_by_name')

    # Print to the browser console (F12)
    # print(results)

    # Show the results to you in a popup
    # alert(f"Scanned: {results['total_scanned']}\nMerged: {results['merged_count']}\nConflicts: {results['conflict_count']}")
    #
    # End of conversion run
    #
    
    self.init_components(**properties)
    self.handler = FieldHandler()

    # 1. Capture incoming record and the FULL search dictionary
    self.current_selected_record = properties.get('record')
    self.last_search_queries = properties.get('search_queries', {})
    self.current_checkbox = None

    self.repeating_panel_1.set_event_handler('x-select-record', self.display_record)

    # 2. Re-hydrate UI if returning from a sub-form
    if self.current_selected_record:
      self.handler.load_fields(self, self.current_selected_record, 'main_search')
      self.summary_box.text = self.current_selected_record['summary']
      self.summary_box.visible = self.summary_label.visible = True

      # 3. If we have saved queries, restore the search boxes and the list
      if self.last_search_queries:
        for field, value in self.last_search_queries.items():
          box = getattr(self, f"{field}_box")
          # If it's a phone, the handler will format it during search_button_click logic
          box.text = value 

          # Re-run the actual search to populate the RepeatingPanel
        results = anvil.server.call('search_for_record', self.last_search_queries)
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

    self.last_search_queries = search_data 
    results = anvil.server.call('search_for_record', search_data)

    # 2. SELECT THE TEMPLATE (No 'from' statements needed here now)
    if res.current_mode == 'mobile':
      self.repeating_panel_1.item_template = ItemTemplateMobile
    else:
      self.repeating_panel_1.item_template = ItemTemplatePC

    self.repeating_panel_1.items = results

  #
  # add update button click
  #
  def add_update_button_click(self, **event_args):
    changes = self.handler.get_changed_data(self)
    if self.current_selected_record and changes:
      anvil.server.call('update_record', self.current_selected_record, changes)
      Notification("Record Updated").show()
      self.handler.sync_ui_state(self, self.current_selected_record)
  """
  #
  # home address button click
  #
  def home_address_button_click(self, **event_args):
    if self.current_selected_record:
      # Capture exactly what is in the boxes right now
      fields = FIELD_CONFIG['main_search']
      current_queries = {f: getattr(self, f"{f}_box").text for f in fields}

      open_form('HomeAddress', 
                record=self.current_selected_record, 
                search_queries=current_queries)
    else:
      alert("Please select a record first.")

  #
  # work address button click
  #
  def work_address_button_click(self, **event_args):
    if self.current_selected_record:
      # Capture exactly what is in the boxes right now
      fields = FIELD_CONFIG['main_search']
      current_queries = {f: getattr(self, f"{f}_box").text for f in fields}

      open_form('WorkAddress', 
                record=self.current_selected_record, 
                search_queries=current_queries)
    else:
      alert("Please select a record first.")

  #
  # family button click
  #
  def family_button_click(self, **event_args):
    if self.current_selected_record:
      # Capture exactly what is in the boxes right now
      fields = FIELD_CONFIG['main_search']
      current_queries = {f: getattr(self, f"{f}_box").text for f in fields}

      open_form('Family', 
                record=self.current_selected_record, 
                search_queries=current_queries)
    else:
      alert("Please select a record first.")
  #
  # contacts button click
  #
  def contacts_button_click(self, **event_args):
    if self.current_selected_record:
      # Capture exactly what is in the boxes right now
      fields = FIELD_CONFIG['main_search']
      current_queries = {f: getattr(self, f"{f}_box").text for f in fields}

      open_form('ContactInfo', 
                record=self.current_selected_record, 
                search_queries=current_queries)
    else:
      alert("Please select a record first.")

  #
  # summary button click
  #
  def summary_button_click(self, **event_args):
    if self.current_selected_record:
      # Capture exactly what is in the boxes right now
      fields = FIELD_CONFIG['main_search']
      current_queries = {f: getattr(self, f"{f}_box").text for f in fields}

      open_form('SummaryData', 
                record=self.current_selected_record, 
                search_queries=current_queries)
    else:
      alert("Please select a record first.")
  """      
  #
  # clear button click
  #
  def clear_button_click(self, **event_args):
    """Resets the search form and clears the results list."""
    # Clear boxes via handler
    self.handler.load_fields(self, None, 'main_search')
    # Reset internal trackers
    self.current_selected_record = None
    if self.current_checkbox:
      self.current_checkbox.checked = False
      self.current_checkbox = None
    # Hide UI elements
    self.summary_box.text = ""
    self.summary_box.visible = self.summary_label.visible = False
    self.repeating_panel_1.items = None

#
# Navigate to Subform
#
    
  def navigate_to_subform(self, form_name):
    if self.current_selected_record:
      open_form(form_name, 
                record=self.current_selected_record, 
                search_queries=self.last_search_queries)
#
# subform button clicks
#
  def work_address_button_click(self, **event_args):
    self.navigate_to_subform('WorkAddress')

  def home_address_button_click(self, **event_args):
    self.navigate_to_subform('HomeAddress')
  
  def family_button_click(self, **event_args):
    self.navigate_to_subform('Family')  

  def contacts_button_click(self, **event_args):
    self.navigate_to_subform('ContactInfo')

  def summary_button_click(self, **event_args):
    self.navigate_to_subform('SummaryData')