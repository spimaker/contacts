from ._anvil_designer import WorkAddressTemplate
from ..FormUtils import FieldHandler

class WorkAddress(WorkAddressTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # 1. Grab the passenger (record)
    record_to_show = properties.get('record')

    # 2. Wire the form with the HOME_ADDRESS config
    FieldHandler().wire_form(
      self, record_to_show, 'work_address',  
      search_queries=properties.get('search_queries')
    )