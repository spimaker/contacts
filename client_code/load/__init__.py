from ._anvil_designer import loadTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables


class load(loadTemplate):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    # Any code you write here will run before the form opens.
    self.phone_keywords = ['phone', 'mobile', 'fax', 'workx']
    self.fields = ['first_name', 'last_name', 'home_address_1', 'home_address_2', 
              'home_city', 'home_state', 'home_postal_code', 'home_phone',
              'work_address_1', 'work_address_2', 'work_city', 'work_state', 
              'work_postal_code', 'workx_phone', 'spouse', 'partner', 'child_1', 
              'child_2', 'child_3', 'home_email', 'mobile', 'fax', 'work_email', 
              'summary', 'info', 'tags', 'type'
             ] 


  @handle("get_record_button", "click")
  def get_record_button_click(self, **event_args):
    self.rec1 = anvil.server.call('dematch_individual_records', self.person_id_1.text)
    self.rec2 = anvil.server.call('dematch_individual_records', self.person_id_2.text)

    records = {1: self.rec1, 2: self.rec2}


    # Fill in the text boxes
    for i in [1,2]:
      record = records[i]
      for field in self.fields:
        component_name = f"{field}_{i}"
        component = getattr(self, component_name)
        component.text = record[field]


  def load_record(self, record, i):
    # This takes the edited text from the screen and puts it into the Row object
    updates = {}
    for field in self.fields:
      component = getattr(self, f"{field}_{i}")
      updates[field] = component.text
      print(f"updates[field] is {updates[field]}")
  
      # Update the actual database row
    anvil.server.call('dematch_record_save', self.person_id, **updates)
    return record



  def save_left_button_click(self, **event_args):
    # 1. Update Rec 1 with the screen values
    self.load_record(self.rec1, 1)
  
    # 2. Delete the OTHER record (Rec 2)
    if self.rec2:
      #self.rec2.delete()
      Notification("Record 1 Saved, Record 2 Deleted").show()
  
      # 3. Clear the form or refresh
    self.get_record_button_click()

  def save_right_button_click(self, **event_args):
    # 1. Update Rec 2 with screen values
    self.load_record(self.rec2, 2)

    # 2. Delete the OTHER record (Rec 1)
    if self.rec1:
      #self.rec1.delete()
      Notification("Record 2 Saved, Record 1 Deleted").show()

    self.get_record_button_click()



  """
    for field in fields:
      box = getattr(form, f"{field}_box")
      box.tag = field 
      val = record[field] if record else ""
      if any(k in field.lower() for k in self.phone_keywords):
        box.text = self.format_phone(val)

    for record in record1:
      print(f"record 1 {record['first_name']} id {record['person_id']}")

    for record in record2:
      print(f"record 2 {record['first_name']} id {record['person_id']} ")

        
    FIELD_CONFIG = {
  'home_address': ['home_address_1', 'home_address_2', 'home_city', 'home_state', 'home_postal_code', 'home_country', 'home_phone'],
  'work_address': ['work_address_1', 'work_address_2', 'work_city', 'work_state', 'work_postal_code', 'work_country', 'workx_phone'],
  'family': ['spouse', 'partner', 'child_1', 'child_2', 'child_3'],
  'contact_info': ['home_email', 'home_phone', 'mobile', 'fax', 'work_email', 'workx_phone'],
  'summary_data': ['summary', 'info', 'tags', 'type'],
  'main_search': ['first_name', 'last_name', 'home_phone', 'mobile', 'home_email', 'home_city']
}

    """
