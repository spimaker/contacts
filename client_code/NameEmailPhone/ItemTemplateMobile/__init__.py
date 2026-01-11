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
    # Finding the parent form using the same logic as PC is safer
    node = self
    while node is not None and node.__class__.__name__ != 'NameEmailPhone':
      node = node.parent

    if node:
      node.display_record(self.item, self.select)