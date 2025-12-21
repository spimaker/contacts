from ._anvil_designer import HomeAddressTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

#
# class HomeAddress
#  

class HomeAddress(HomeAddressTemplate):
  def __init__(self, record=None, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)
    self.record = record

    
    if record:
      # This will list all valid column names in the Output window
      print(f"Record keys: {list(dict(record).keys())}")
    
    print(f"DEBUG: Record is {self.record}")
    
      # Now try to set the text
    if self.record is not None:
      
      # --- SET TAGS (Matches DB Column Names) ---
      self.home_address_1_box.tag = 'home_address_1'
      self.home_address_2_box.tag = 'home_address_2'
      self.home_city_box.tag = 'home_city'
      self.home_state_box.tag = 'home_state'
      self.home_postal_code_box.tag = 'home_postal_code'
      self.home_country_box.tag = 'home_country'
      self.home_phone_box.tag = 'home_phone'
      
      # Print these to the console to see if the data is actually there
      print(f"Address 1 from DB: {self.record['home_address_1']}")
      
      # Use direct bracket access
      self.full_name_box.text        = self.record['full_name']
      self.home_address_1_box.text   = self.record['home_address_1']
      self.home_address_2_box.text   = self.record['home_address_2']
      self.home_city_box.text        = self.record['home_city']
      self.home_state_box.text       = self.record['home_state']
      self.home_postal_code_box.text = self.record['home_postal_code']
      self.home_country_box.text     = self.record['home_country']
      self.home_phone_box.text     = self.record['home_phone']

  #
  # save_button_click
  #
  
  @handle("save_button", "click")
  def save_button_click(self, **event_args):
    all_boxes = [self.home_address_1_box, self.home_address_2_box, 
                 self.home_city_box, self.home_state_box, 
                 self.home_postal_code_box, self.home_country_box,
                 self.home_phone_box]

    # 2. Build a dictionary of changes (only for the 'red' dirty fields)
    changes = {box.tag: box.text for box in all_boxes if box.foreground == "red"}

    if not changes:
      Notification("No changes to save.").show()
      return
    
    # 3. Call the Server Module
    # We pass the record (the row) and our dictionary of changes
    anvil.server.call('update_home_address', self.record, changes)

    # 4. Clean up the UI
    for box in all_boxes:
      box.foreground = "" # Reset colors to default
      box.italic = False

    self.save_button.visible = False
    
    Notification("Address updated via Server!").show()

    # This is the "Return" part. 
    # Pass the record back so the next form loads the same person.
    open_form('NameEmailPhone', record=self.record)

  #
  # generic_lost_focus
  #
  
  def generic_lost_focus(self, **event_args):
    sender = event_args.get('sender')
    db_key = sender.tag  # This gets the name we typed in the 'tag' property

    if self.record and db_key:
      if sender.text != (self.record[db_key] or ""):
        sender.foreground = "red" 
        sender.italic = True # Optional: make it italic too!
      else:
        sender.foreground = ""
        sender.italic = False  

    # Enable the save button if the color is red
    self.save_button.visible = any(
      box.foreground == "red" for box in [self.home_address_1_box, self.home_address_2_box, 
                                          self.home_city_box, self.home_state_box, 
                                          self.home_postal_code_box, self.home_country_box, 
                                          self.home_phone_box]
    )