from ._anvil_designer import WorkAddressTemplate
from ..FormUtils import FieldHandler

class WorkAddress(WorkAddressTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # One line to wire the fields and the button trio
    FieldHandler().wire_form(
      self, 
      properties.get('record'), 
      'work_address', 
      search_queries=properties.get('search_queries')
    )