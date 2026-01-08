from ._anvil_designer import ItemTemplatePCTemplate
from anvil import *

class ItemTemplatePC(ItemTemplatePCTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    if self.item:
      # These names must match the 'name' property of your labels in the designer
      self.first_name_display.text = self.item['first_name'] or ""
      self.last_name_display.text = self.item['last_name'] or ""
      self.home_email_display.text = self.item['home_email'] or ""
      self.mobile_display.text = self.item['mobile'] or ""

  def select_checkbox_change(self, **event_args):
    """Notify NameEmailPhone that this record was selected"""
    self.parent.raise_event('x-select-record', 
                            record=self.item, 
                            sender_checkbox=self.select)