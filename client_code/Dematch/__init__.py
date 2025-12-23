from ._anvil_designer import DematchTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables


class Dematch(DematchTemplate):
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
              'summary', 'info', 'tags', 'type', 'person_id'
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
    updates = {}
    for field in self.fields:
      component = getattr(self, f"{field}_{i}")
      val = component.text
  
      # FIX: If the field is 'person_id', convert it to an integer
      if field == 'person_id' and val:
        try:
          updates[field] = int(val)
        except ValueError:
          updates[field] = 0 # or handle error
      else:
        updates[field] = val
  
      # Now call the server with the cleaned dictionary
    person_id_record = updates.get('person_id', 0)
    anvil.server.call('dematch_record_save', person_id_record, updates)



  def save_left_button_click(self, **event_args):
    if self.rec1 and self.rec2:
      # Gather the data from the left side (Record 1)
      updates = {}
      for field in self.fields:
        val = getattr(self, f"{field}_1").text
        # Keep our integer conversion for the person_id
        updates[field] = int(val) if field == 'person_id' else val
  
        # Call the combined Server function
        # Pass: Survivor ID, The Data, and the Duplicate ID to kill
      success = anvil.server.call('dematch_and_delete', 
                                  self.rec1['person_id'], 
                                  updates, 
                                  self.rec2['person_id'])
  
      if success:
        Notification("Merged successfully! Duplicate deleted.").show()
        # Clear the form
        self.rec1 = None
        self.rec2 = None
      else:
        alert("Could not find one of the records to process.")
  
  def save_right_button_click(self, **event_args):
    if self.rec1 and self.rec2:
      # Gather the data from the right side (Record 2)
      updates = {}
      for field in self.fields:
        val = getattr(self, f"{field}_2").text
        # Keep our integer conversion for the person_id
        updates[field] = int(val) if field == 'person_id' else val
      
        # Call the combined Server function
        # Pass: Survivor ID, The Data, and the Duplicate ID to kill
      success = anvil.server.call('dematch_and_delete', 
                                  self.rec2['person_id'], 
                                  updates, 
                                  self.rec1['person_id'])
    
      if success:
        Notification("Merged successfully! Duplicate deleted.").show()
        # Clear the form
        self.rec1 = None
        self.rec2 = None
      else:
        alert("Could not find one of the records to process.")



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
