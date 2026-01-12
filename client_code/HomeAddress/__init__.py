from ._anvil_designer import HomeAddressTemplate
from ..FormUtils import FieldHandler

class HomeAddress(HomeAddressTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # This wires the fields, the Save & Return, the Reset, and the Cancel buttons
    FieldHandler().wire_form(
      self, 
      properties.get('record'), 
      'home_address', 
      search_queries=properties.get('search_queries')
    )