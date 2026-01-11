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
    self.init_components(**properties)
    self.handler = FieldHandler()

    # 1. Initialize trackers and capture passed data
    self.current_checkbox = None
    self.current_selected_record = properties.get('record')
    self.last_search_queries = properties.get('search_queries', {})

    # 2. Re-register the UI boxes for the handler
    self.first_name_box.tag = "first_name"
    self.last_name_box.tag = "last_name"
    self.home_phone_box.tag = "home_phone"
    self.mobile_box.tag = "mobile_phone"
    self.home_email_box.tag = "home_email"
    self.home_city_box.tag = "home_city"

    self.boxes = [
      self.first_name_box, self.last_name_box, self.home_phone_box,
      self.mobile_box, self.home_email_box, self.home_city_box
    ]

    # 3. RESTORE SEARCH STATE (If returning from a subform)
    if self.last_search_queries:
      # Restore the text in the search boxes
      for field, value in self.last_search_queries.items():
        box = getattr(self, f"{field}_box", None)
        if box: 
          box.text = value 

      # Re-run the search to fill the repeating panel
      results = anvil.server.call('search_for_record', self.last_search_queries)
      self.repeating_panel_1.items = results

    # 4. RESTORE RECORD SELECTION (If returning from a subform)
    if self.current_selected_record:
      # Fill the editing boxes with the selected record's data
      self.handler.load_fields(self, self.current_selected_record, 'main_search')

      # Populate the summary box
      self.summary_box.text = self.current_selected_record['summary']
      self.summary_box.visible = self.summary_label.visible = True

      # Show the action buttons
      self.add_update_button.visible = True
      self.clear_button.visible = True
      self.delete_button.visible = True

      # --- SYNC THE CHECKBOX ---
      # Loop through the rows we just created in the repeating panel
      # to find the one that matches our record and check its box.
      for row in self.repeating_panel_1.get_components():
        if row.item == self.current_selected_record:
          row.select.checked = True
          self.current_checkbox = row.select
          break
    else:
      # Start with buttons hidden if no record is selected
      self.add_update_button.visible = False
      self.clear_button.visible = False
      self.delete_button.visible = False

      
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


      # Show the Add/Update and Clear buttons because a record is now loaded for editing
      self.add_update_button.visible = True
      self.clear_button.visible = True
      self.delete_button.visible = True
    else:
      self.current_checkbox = None
      self.current_selected_record = None
      self.handler.load_fields(self, None, 'main_search')
      self.summary_box.text = ""
      self.summary_box.visible = self.summary_label.visible = False
      
      # Hide the Add/Update and Clear buttons because the form is cleared/empty
      self.add_update_button.visible = False
      self.clear_button.visible = False
      self.delete_button.visible = False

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

    # Check if we actually have data to save first
    if not changes:
      Notification("No data entered").show()
      return

    if self.current_selected_record:
      # --- UPDATE EXISTING ---
      anvil.server.call('update_record', self.current_selected_record, changes)
      Notification("Record Updated").show()
    else:
      # --- ADD NEW ---
      # Capture the new record so the form knows what it's looking at now
      new_rec = anvil.server.call('add_record', changes)
      self.current_selected_record = new_rec
      Notification("New Record Added").show()

    # Reset UI (turn text black, etc.)
    self.handler.sync_ui_state(self, self.current_selected_record)
       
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

    # --- Make Add/Update and Clear butttons non-visible
    self.add_update_button.visible = False
    self.clear_button.visible = False

# 
# delete button click
#
  def delete_button_click(self, **event_args):
    # 1. Ask for confirmation
    if confirm("Are you sure you want to delete this contact? This cannot be undone."):
      # 2. Call the server to delete
      anvil.server.call('delete_record', self.current_selected_record)
      Notification("Record Deleted").show()

    # 3. Clean up the UI
    # We reuse your clear_button_click logic to reset the form and hide buttons
    self.clear_button_click()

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