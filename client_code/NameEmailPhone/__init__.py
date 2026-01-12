from ._anvil_designer import NameEmailPhoneTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
from ..FormUtils import FieldHandler, FIELD_CONFIG
from ..ButtonAction import ButtonAction
import re

# Template imports for responsive display
from .ItemTemplatePC import ItemTemplatePC
from .ItemTemplateMobile import ItemTemplateMobile
from responsive import responsive as res

class NameEmailPhone(NameEmailPhoneTemplate):
  def __init__(self, **properties):
    print("LOG: __init__ Started")
    # 1. Initialize UI components
    self.init_components(**properties)
    self.handler = FieldHandler()
    print("LOG: UI and Handler Initialized")

    # 2. Setup Boxes with individual error trapping
    field_list = ['first_name', 'last_name', 'home_phone', 'mobile', 'home_email', 'home_city']
    self.boxes = []

    for f in field_list:
      try:
        box_name = f"{f}_box"
        box = getattr(self, box_name)
        box.tag = f  # Database column mapping

        # Programmatic event wiring (The "Weld")
        box.set_event_handler('change', self.any_box_change)
        box.set_event_handler('lost_focus', self.generic_lost_focus)

        self.boxes.append(box)
        print(f"LOG: Successfully wired {box_name}")
      except AttributeError:
        print(f"LOG: CRITICAL - Could not find '{f}_box' in the Designer. Please check the component name!")
      except Exception as e:
        print(f"LOG: Unexpected error wiring {f}: {str(e)}")

    print(f"LOG: Wiring complete. Total boxes active: {len(self.boxes)}")

    # 3. Initialize data trackers
    self.current_checkbox = None
    self.current_selected_record = properties.get('record')
    self.last_search_queries = properties.get('search_queries', {})

    # 4. RESTORE SEARCH STATE (Coming back from subforms)
    if self.last_search_queries:
      print("LOG: Restoring previous search results")
      for field, value in self.last_search_queries.items():
        box = getattr(self, f"{field}_box", None)
        if box: 
          box.text = value 

      results = anvil.server.call('search_for_record', self.last_search_queries)

      # Determine device template
      if res.current_mode == 'mobile':
        self.repeating_panel_1.item_template = ItemTemplateMobile
      else:
        self.repeating_panel_1.item_template = ItemTemplatePC

      self.repeating_panel_1.items = results

    # 5. RESTORE RECORD SELECTION (Coming back from subforms)
    if self.current_selected_record:
      p_id = self.current_selected_record['person_id'] if self.current_selected_record else 'New'
      print(f"LOG: Loading record ID: {p_id}")
      self.handler.load_fields(self, self.current_selected_record, 'main_search')

      # Summary and Labels
      self.summary_box.text = self.current_selected_record['summary'] if self.current_selected_record else ''
      self.summary_box.visible = self.summary_label.visible = True

      # Show the action buttons
      self.save_button.visible = True
      self.clear_button.visible = True
      self.delete_button.visible = True

      # Find and check the checkbox in the list
      for row in self.repeating_panel_1.get_components():
        if row.item == self.current_selected_record:
          row.select.checked = True
          self.current_checkbox = row.select
          break
    else:
      print("LOG: No record selected (New Entry mode)")
      self.save_button.visible = False
      self.clear_button.visible = False
      self.delete_button.visible = False

    print("LOG: __init__ Completed Successfully")
  # --- EVENT HANDLERS ---

  def any_box_change(self, **event_args):
    """Triggered every time a user types in a box on the main form."""
    self.save_button.visible = True
    print("DEBUG: any_box_change triggered!") 
    ButtonAction.handle_change(self)

  def generic_lost_focus(self, **event_args):
    """Triggered when a user tabs out of a box on the main form."""
    print(f"DEBUG: lost_focus triggered on {event_args['sender'].tag}")
    ButtonAction.handle_lost_focus(self, event_args['sender'], 'main_search')

  def display_record(self, record, sender_checkbox, **event_args):
    """Handles selecting a record from the search results list."""
    if self.current_checkbox and self.current_checkbox != sender_checkbox:
      self.current_checkbox.checked = False

    if sender_checkbox.checked:
      self.current_checkbox = sender_checkbox
      self.current_selected_record = record
      self.handler.load_fields(self, self.current_selected_record, 'main_search')
      self.summary_box.text = record['summary']
      self.summary_box.visible = self.summary_label.visible = True

      self.save_button.visible = True
      self.clear_button.visible = True
      self.delete_button.visible = True
    else:
      self.clear_button_click()

  def search_button_click(self, **event_args):
    """Executes the search and populates the repeating panel."""
    field_list = ['first_name', 'last_name', 'home_phone', 'mobile', 'home_email', 'home_city']
    search_data = {}
    for f in field_list:
      val = getattr(self, f"{f}_box").text
      if val:
        # Strip non-digits for phone searches
        if 'phone' in f or 'mobile' in f:
          val = re.sub(r"\D", "", val)
        search_data[f] = val

    if not any(search_data.values()):
      alert("Please enter at least one search criteria.")
      return

    self.last_search_queries = search_data 
    results = anvil.server.call('search_for_record', search_data)

    if res.current_mode == 'mobile':
      self.repeating_panel_1.item_template = ItemTemplateMobile
    else:
      self.repeating_panel_1.item_template = ItemTemplatePC

    self.repeating_panel_1.items = results

  def save_button_click(self, **event_args):
    """Uses the central ButtonAction logic to save/update the record."""
    ButtonAction.handle_save(self, 'main_search')

  def clear_button_click(self, **event_args):
    """Resets the form to a blank state."""
    self.handler.load_fields(self, None, 'main_search')
    self.current_selected_record = None
    if self.current_checkbox:
      self.current_checkbox.checked = False
      self.current_checkbox = None

    self.summary_box.text = ""
    self.summary_box.visible = self.summary_label.visible = False
    self.save_button.visible = False
    self.clear_button.visible = False
    self.delete_button.visible = False

  def delete_button_click(self, **event_args):
    """Deletes the current record after confirmation."""
    if confirm("Are you sure you want to delete this contact?"):
      anvil.server.call('delete_record', self.current_selected_record)
      Notification("Record Deleted").show()
      self.clear_button_click()
      # Refresh search results
      if self.last_search_queries:
        self.search_button_click()

  # --- NAVIGATION ---

  def navigate_to_subform(self, form_name):
    if self.current_selected_record:
      open_form(form_name, 
                record=self.current_selected_record, 
                search_queries=self.last_search_queries)
    else:
      alert("Please select or save a record first.")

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