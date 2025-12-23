from ._anvil_designer import ItemTemplate1Template
from anvil import *

class ItemTemplate1(ItemTemplate1Template):

  def __init__(self, **properties):
    self.init_components(**properties)

    # self.item is the database row
    if self.item:
      # Use bracket notation instead of .get()
      # We use 'or ""' to ensure if the DB value is None, it shows an empty string
      self.first_name_display.text = self.item['first_name'] or ""
      self.last_name_display.text = self.item['last_name'] or ""
      self.home_email_display.text = self.item['home_email'] or ""
      self.mobile_display.text = self.item['mobile'] or ""

    
  def select_checkbox_change(self, **event_args):
    """This is the checkbox inside the row."""
    # When clicked, tell the Parent Form (NameEmailPhone) 
    # to display this specific record.
    # print(f"DEBUG: Row checkbox clicked for {self.item['last_name']}")
    self.parent.raise_event('x-select-record', 
                            record=self.item, 
                            sender_checkbox=self.select)