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
    # Search upwards through the UI tree to find the main form by name
    node = self
    while node is not None and node.__class__.__name__ != 'NameEmailPhone':
      node = node.parent

    if node:
      # We found the form! Call the display_record method
      node.display_record(self.item, self.select_checkbox)
    else:
      # If this prints, it means the template isn't properly attached to the form
      print("DEBUG: Could not find NameEmailPhone parent form")