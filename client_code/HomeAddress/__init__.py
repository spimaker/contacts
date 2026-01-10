from ._anvil_designer import HomeAddressTemplate
from ..FormUtils import FieldHandler
import anvil.server

class HomeAddress(HomeAddressTemplate):
  def __init__(self, **properties):
    # 1. Initialize the handler FIRST (prevents AttributeError if events fire during load)
    self.handler = FieldHandler()

    # 2. Capture data passed from the main form
    # MUST be named 'current_selected_record' for the FieldHandler to find it
    self.current_selected_record = properties.get('record')
    self.last_search_queries = properties.get('search_queries', {})

    # 3. Standard Anvil initialization
    self.init_components(**properties)

    # 4. Map Tags (Must match your Data Table column names exactly)
    self.home_address_1_box.tag = "home_address_1"
    self.home_address_2_box.tag = "home_address_2"
    self.home_city_box.tag = "home_city"
    self.home_state_box.tag = "home_state"
    self.home_postal_code_box.tag = "home_postal_code"
    self.home_country_box.tag = "home_country"
    self.home_phone_box.tag = "home_phone"

    # 5. Register the boxes into a list for the handler to loop through
    self.boxes = [
      self.home_address_1_box,
      self.home_address_2_box,
      self.home_city_box,
      self.home_state_box,
      self.home_postal_code_box,
      self.home_country_box,
      self.home_phone_box
    ]

    # 6. Load existing data if a record is selected
    if self.current_selected_record:
      # Display the name at the top (non-editable helper field)
      self.full_name_box.text = self.current_selected_record['full_name']   

      # Use the handler to fill the address fields using the 'home_address' config
      self.handler.load_fields(self, self.current_selected_record, 'home_address')

      # 7. Start with the Save & Return button hidden
    self.save_button.visible = False

    # --- EVENT HANDLERS ---

  #
  # Any box change
  #
  def any_box_change(self, **event_args):
    """Connected to the 'change' event of all text boxes."""
    # Show the button immediately so the user knows they have unsaved work
    self.save_button.visible = True

  #
  # generic_lost_focus
  #
  def generic_lost_focus(self, **event_args):
    """Connected to the 'lost_focus' event of all text boxes."""
    # Use handler to format text and turn it RED if it differs from the DB
    self.handler.format_and_compare(self, event_args['sender'], 'home_address')

  #
  # save button click
  #
  def save_button_click(self, **event_args):
    """Saves changes and returns to the main NameEmailPhone form."""
    changes = self.handler.get_changed_data(self)

    if changes and self.current_selected_record:
      # Save the specific changes found by the handler
      anvil.server.call('update_record', self.current_selected_record, changes)
      anvil.Notification("Home Address Updated").show()

    # Return to main form while preserving the current record and search state
    anvil.open_form('NameEmailPhone', 
                    record=self.current_selected_record, 
                    search_queries=self.last_search_queries)
  
  #
  # cancel button click
  #
  def cancel_button_click(self, **event_args):
    """Checks for unsaved changes before returning to the main form."""

    # If the save button is visible, it means the form is 'dirty' (has red text)
    if self.save_button.visible:
      user_choice = confirm("You have unsaved changes. Are you sure you want to discard them?")
      if not user_choice:
        return # User clicked 'Cancel' on the popup, so stay on this form

    
    # Pass the full dictionary back
    open_form('NameEmailPhone', record=self.record, search_queries=self.search_queries)

  #
  # reset button click
  #
  def reset_button_click(self, **event_args):
    self.handler.load_fields(self, self.record, 'home_address')
    self.handler.sync_ui_state(self, self.record)

 

  