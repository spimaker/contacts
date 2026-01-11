from ._anvil_designer import FamilyTemplate
from ..FormUtils import FieldHandler
from ..ButtonAction import ButtonAction

class Family(FamilyTemplate):
  def __init__(self, **properties):
    # 1. Initialize logic and data
    self.handler = FieldHandler()
    self.current_selected_record = properties.get('record')
    self.last_search_queries = properties.get('search_queries', {})

    self.init_components(**properties)

    # 2. Load the data
    if self.current_selected_record:
      # Display the person's name at the top
      self.full_name_box.text = self.current_selected_record['full_name']

      # Tell the handler to use the 'family' list from FIELD_CONFIG
      self.handler.load_fields(self, self.current_selected_record, 'family')

    # 3. Initial UI state
    self.save_button.visible = self.reset_button.visible = False

  # --- EVENT HANDLERS ---

  def any_box_change(self, **event_args):
    # Triggers ButtonAction to show Save/Reset buttons
    ButtonAction.handle_change(self)

  def generic_lost_focus(self, **event_args):
    # Passes 'family' so handler knows which DB columns to compare against
    ButtonAction.handle_lost_focus(self, event_args['sender'], 'family')

  def save_button_click(self, **event_args):
    # Saves changes to the 'family' fields and returns home
    ButtonAction.handle_save(self, 'family')

  def cancel_button_click(self, **event_args):
    # Checks for unsaved changes and returns home
    ButtonAction.handle_cancel(self)

  def reset_button_click(self, **event_args):
    # Reverts all 'family' fields to original DB values
    ButtonAction.handle_reset(self, 'family')