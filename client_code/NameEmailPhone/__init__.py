from ._anvil_designer import NameEmailPhoneTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables


class NameEmailPhone(NameEmailPhoneTemplate):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    self.init_components(**properties)

    # Any code you write here will run before the form opens.

  @handle("search_button", "click")
  def search_button_click(self, **event_args):
    # Search for record
    
  @handle("add_update_button", "click")
  def add_update_button_click(self, **event_args):
    # Record exists, Update
    # Record does not exist, Add
    