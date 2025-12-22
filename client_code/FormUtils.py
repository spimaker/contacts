import anvil.server
import re

# THE LISTS - Centralized Registry
FIELD_CONFIG = {
  'home_address': ['home_address_1', 'home_address_2', 'home_city', 'home_state', 'home_postal_code', 'home_country', 'home_phone'],
  'work_address': ['work_address_1', 'work_address_2', 'work_city', 'work_state', 'work_postal_code', 'work_country', 'work_phone'],
  'family': ['spouse', 'partner', 'child_1', 'child_2', 'child_3'],
  'contact_info': ['home_email', 'home_phone', 'mobile', 'fax', 'work_email', 'work_phone'],
  'summary_data': ['summary', 'info', 'tags', 'type'],
  'main_search': ['first_name', 'last_name', 'home_phone', 'mobile', 'home_email', 'home_city']
}

class FieldHandler:
  """The engine that processes field lists and updates UI components."""

  def __init__(self):
    # Keywords to identify phone fields (updated to include 'work')
    self.phone_keywords = ['phone', 'mobile', 'fax', 'work']
#
# format phone
#  
  def format_phone(self, text):
    """Standardizes raw digits to (nnn) nnn-nnnn xnnnn"""
    if not text:
      return ""
      # Strip to digits first to ensure we aren't double-formatting
    digits = re.sub(r"\D", "", str(text))
    length = len(digits)

    if length < 10:
      return digits # Return raw if not a full number

    area, prefix, line = digits[0:3], digits[3:6], digits[6:10]
    ext = digits[10:]

    formatted = f"({area}) {prefix}-{line}"
    return f"{formatted} x{ext}" if ext else formatted
  #
  # load fields
  #  
  def load_fields(self, form, record, config_key):
    """Loads and formats data for the UI."""
    fields = FIELD_CONFIG[config_key]
    form.boxes = []

    for field in fields:
      box = getattr(form, f"{field}_box")
      box.tag = field 
      val = record[field] if record else ""

      # Format for display if it's a phone field
      if any(k in field.lower() for k in self.phone_keywords):
        box.text = self.format_phone(val)
      else:
        box.text = val
      form.boxes.append(box)

  #
  # get changed data
  #  
  def get_changed_data(self, form):
    """Strips formatting before returning data to be saved."""
    changes = {}
    if hasattr(form, 'boxes'):
      for box in form.boxes:
        if box.foreground == "red":
          val = box.text
          # If it's a phone, strip it back to raw digits for the DB
          if any(k in box.tag.lower() for k in self.phone_keywords):
            val = re.sub(r"\D", "", str(val))
          changes[box.tag] = val
    return changes 
  #
  # load fields
  #  
  def load_fields(self, form, record, config_key):
    """Initial load of data into form text boxes from the FIELD_CONFIG."""
    fields = FIELD_CONFIG[config_key]
    form.boxes = []

    for field in fields:
      # Assumes your text boxes are named 'field_name_box'
      box = getattr(form, f"{field}_box")
      box.tag = field  # Store the DB column name in the tag for later sync

      val = record[field] if record else ""

      # Auto-format phones during the initial load
      if any(k in field.lower() for k in self.phone_keywords):
        box.text = self.format_phone(val)
      else:
        box.text = val

      form.boxes.append(box)
  #
  # sync ui state
  #  
  def sync_ui_state(self, form, record):
    """Highlights changed fields in red and auto-formats phone inputs."""
    """Standard synchronization with Raw vs Formatted comparison."""
    any_changes = False
    for box in form.boxes:
      field_name = box.tag.lower()
      is_phone = any(k in field_name for k in self.phone_keywords)
  
      # 1. Formatting for the UI
      if is_phone:
        box.text = self.format_phone(box.text)
  
        # 2. Extract Values and handle None/Nulls
      current_val = box.text if box.text else ""
      db_val = record[box.tag] if (record and record[box.tag]) else ""
  
      # 3. Standardize for comparison
      if is_phone:
        # Compare only the digits
        comp_current = re.sub(r"\D", "", str(current_val))
        comp_db = re.sub(r"\D", "", str(db_val))
      else:
        # Compare trimmed strings
        comp_current = str(current_val).strip()
        comp_db = str(db_val).strip()
  
        # 4. Perform the Dirty Check
      is_dirty = comp_current != comp_db
  
      # 5. Apply Styles
      box.foreground = "red" if is_dirty else ""
      box.italic = is_dirty
  
      if is_dirty: 
        any_changes = True
  
    if hasattr(form, 'save_button'):
      form.save_button.visible = any_changes

    # Toggle BOTH buttons based on if the form is "dirty"
    if hasattr(form, 'save_button'):
      form.save_button.visible = any_changes
    if hasattr(form, 'reset_button'):
      form.reset_button.visible = any_changes
      
