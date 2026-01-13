from ._anvil_designer import ContactInfoTemplate
from ..FormUtils import FieldHandler

class ContactInfo(ContactInfoTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)
  
    # 1. Grab the passenger (record)
    record_to_show = properties.get('record')
  
    # 2. Wire the form with the HOME_ADDRESS config
    FieldHandler().wire_form(
      self, record_to_show, 'contact_info',  
      search_queries=properties.get('search_queries')
  )