from ._anvil_designer import ItemTemplateMobileTemplate
from anvil import *

class ItemTemplateMobile(ItemTemplateMobileTemplate):
  def __init__(self, **properties):
    self.init_components(**properties)

    # This maps the database columns to your new labels
    if self.item:
      self.first_name_display.text = self.item['first_name'] or ""
      self.last_name_display.text = self.item['last_name'] or ""
      self.home_email_display.text = self.item['home_email'] or ""
      self.mobile_display.text = self.item['mobile'] or ""

  def select_checkbox_change(self, **event_args):
    """Allows the main search screen to react when this card is checked"""
    self.parent.raise_event('x-select-record', 
                            record=self.item, 
                            sender_checkbox=self.select)