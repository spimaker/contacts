from ._anvil_designer import ContactInfoTemplate
from ..FormUtils import FieldHandler

class ContactInfo(ContactInfoTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # Wire everything up in one shot
    FieldHandler().wire_form(
      self, 
      properties.get('record'), 
      'contact_info', 
      search_queries=properties.get('search_queries')
    )