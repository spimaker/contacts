from ._anvil_designer import FamilyTemplate
from ..FormUtils import FieldHandler

class Family(FamilyTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # Wire everything up using the 'family' config key
    FieldHandler().wire_form(
      self, 
      properties.get('record'), 
      'family', 
      search_queries=properties.get('search_queries')
    )