from ._anvil_designer import SummaryDataTemplate
from ..FormUtils import FieldHandler
from ..ButtonAction import ButtonAction

class SummaryData(SummaryDataTemplate):
  def __init__(self, **properties):
    # 1. Setup Logic and Data
    self.handler = FieldHandler()
    self.current_selected_record = properties.get('record')
    self.last_search_queries = properties.get('search_queries', {})

    self.init_components(**properties)

    # 2. Load the data using 'summary_data' configuration
    if self.current_selected_record:
      # Display the person's name at the top
      self.full_name_box.text = self.current_selected_record['full_name']

      # Tell the handler to use the 'summary_data' list from FIELD_CONFIG
      self.handler.load_fields(self, self.current_selected_record, 'summary_data')

    # 3. Initial UI state
    self.save_button.visible = self.reset_button.visible = False

  # --- EVENT HANDLERS ---

  def any_box_change(self, **event_args):
    ButtonAction.handle_change(self)

  def generic_lost_focus(self, **event_args):
    # Passes 'summary_data' so handler knows which DB columns to compare against
    ButtonAction.handle_lost_focus(self, event_args['sender'], 'summary_data')

  def save_button_click(self, **event_args):
    ButtonAction.handle_save(self, 'summary_data')

  def cancel_button_click(self, **event_args):
    ButtonAction.handle_cancel(self)

  def reset_button_click(self, **event_args):
    ButtonAction.handle_reset(self, 'summary_data')