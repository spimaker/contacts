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
    

  @handle("get_record_button", "click")
  def get_record_button_click(self, **event_args):
    anvil.server.call('dematch_individual_records', self.record_id_1, self.record_id_2)