from ._anvil_designer import ItemTemplate1Template
from anvil import *

class ItemTemplate1(ItemTemplate1Template):

  def __init__(self, **properties):
    self.init_components(**properties)

    # Add a guard to check if item exists
    if self.item:
      self.first_name_display.text = self.item.get('first_name', '')
      self.last_name_display.text = self.item.get('last_name', '')
      self.home_email_display.text = self.item.get('home_email', '')
      
  def select_checkbox_change(self, **event_args):
    """This is the checkbox inside the row."""
    # When clicked, tell the Parent Form (NameEmailPhone) 
    # to display this specific record.
    self.parent.raise_event('x-select-record', 
                            record=self.item, 
                            sender_checkbox=self.select_checkbox)