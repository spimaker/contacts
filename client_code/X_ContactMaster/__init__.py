from ._anvil_designer import X_ContactMasterTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

class X_ContactMaster(X_ContactMasterTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

  

  @handle("button_1", "click")
  def x_button_1_click(self, **event_args):
    # Change the button text so you know it's working
    self.button_1.text = "Importing... Please wait"
    self.button_1.enabled = False 

    # Call the server function
    # result = anvil.server.call('run_one_time_import')
    result = anvil.server.call('build_full_name')
    

    # Show the result and reset the button
    alert(result)
    #self.button_1.text = "Import Complete"
    self.button_1.text = "Build Full Name Complete"