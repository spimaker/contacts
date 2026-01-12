from ._anvil_designer import HomeAddressTemplate
from ..FormUtils import FieldHandler

class HomeAddress(HomeAddressTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # 1. Grab the passenger (record)
    record_to_show = properties.get('record')

    # 2. Wire the form with the HOME_ADDRESS config
    FieldHandler().wire_form(
      self, record_to_show, 'home_address',  
      search_queries=properties.get('search_queries')
    )