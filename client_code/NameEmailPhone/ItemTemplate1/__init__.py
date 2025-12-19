from ._anvil_designer import ItemTemplate1Template
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables


class ItemTemplate1(ItemTemplate1Template):

  @handle("select", "change")
  def select_change(self, **event_args):
    # Only propagate if the checkbox is actually checked
    if self.select.checked:
      # We 'raise' an event that the parent form will listen for
      # We pass 'self.item' (the record) as an argument
      self.parent.raise_event('x-select-record', record=self.item)


