from ._anvil_designer import HomeAddressTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables


class HomeAddress(HomeAddressTemplate):
  def __init__(self, record=None, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    if record:
      # This will list all valid column names in the Output window
      print(f"Record keys: {list(record.keys())}") 
    
      # Now try to set the text
      self.full_name_box.text = record['full_name']
