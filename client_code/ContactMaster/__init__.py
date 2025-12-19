from ._anvil_designer import ContactMasterTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

class ContactMaster(ContactMasterTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # Call the server and show the result in a popup
    result = anvil.server.call('get_data_from_csv')
    alert(result)