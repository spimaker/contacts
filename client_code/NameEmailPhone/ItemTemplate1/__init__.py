from ._anvil_designer import ItemTemplate1Template
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables


class ItemTemplate1(ItemTemplate1Template):

  @handle("select", "change")
  def select_change(self, **event_args):
    if self.select.checked:
      # Send the record data
      self.parent.raise_event('x-select-record', 
                              record=self.item,
                              sender_checkbox=self.select)
    else:
      # Send 'None' to signal the box was unchecked
      self.parent.raise_event('x-select-record', record=None)

