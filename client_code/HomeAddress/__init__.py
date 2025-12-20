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
    self.record = record

    """
    if record:
      # This will list all valid column names in the Output window
      print(f"Record keys: {list(dict(record).keys())}")
    """
    
      # Now try to set the text
    if self.record is not None:
      # Use direct bracket access
      self.full_name_box.text        = self.record['full_name']
      self.home_address_1_box.text   = self.record['home_address_1']
      self.home_address_2_box.text   = self.record['home_address_2']
      self.home_city_box.text        = self.record['home_city']
      self.home_state_box.text       = self.record['home_state']
      self.home_postal_code_box.text = self.record['home_postal_code']
      self.home_country_box.text     = self.record['home_country']
      self.home_phone_box.text     = self.record['home_phone']

  @handle("save_button", "click")
  def save_button_click(self, **event_args):
    # Create a dictionary of the new values
    data = {
      'home_address_1': self.home_address_1_box.text,
      'home_address_2': self.home_address_2_box.text,
      'home_city': self.home_city_box.text,
      'home_state': self.home_state_box.text,
      'home_postal_code': self.home_postal_code_box.text,
      'home_country': self.home_country_box.text,
      'home_phone': self.home_phone_box.text,
    }
    # Call the server function
    anvil.server.call('update_home_address', self.record, data)

    Notification("Saved via Server!").show()
    open_form('NameEmailPhone')