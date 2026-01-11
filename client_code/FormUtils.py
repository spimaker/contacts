import anvil.server
import re

# Configuration mapping for field-specific logic
FIELD_CONFIG = {
  'main_search': ['first_name', 'last_name', 'home_phone', 'mobile', 'home_email', 'home_city'],
  'work_address': ['work_address_1', 'work_address_2', 'work_city', 'work_state', 'work_zip', 'work_phone'],
  'home_address': ['home_address_1', 'home_address_2', 'home_city', 'home_state', 'home_zip'],
  'family': ['spouse_name', 'children_names', 'anniversary_date'],
  'contact_info': ['primary_email', 'secondary_email', 'website', 'linkedin_profile']
}

class FieldHandler:
  def __init__(self):
    self.phone_keywords = ['phone', 'mobile', 'fax']

  def format_phone(self, text):
    """Standardizes phone input to (XXX) XXX-XXXX."""
    if not text: return ""
    digits = re.sub(r"\D", "", text)
    if len(digits) == 10:
      return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
    return text

  def load_fields(self, form, record, config_key):
    """Populates UI boxes from a database record."""
    fields = FIELD_CONFIG.get(config_key, [])
    for field in fields:
      box = getattr(form, f"{field}_box", None)
      if box:
        val = record[field] if (record and record[field]) else ""
        box.text = val
        box.foreground = "black" # Reset color on load
        box.italic = False

        # Ensure UI state is synced (button visibility)
    self.sync_ui_state(form, record)

  def get_changed_data(self, form, record, config_key):
    """Returns a dictionary of fields that differ from the database."""
    fields = FIELD_CONFIG.get(config_key, [])
    changes = {}

    for field in fields:
      box = getattr(form, f"{field}_box", None)
      if box:
        ui_val = box.text or ""
        db_val = record[field] if (record and record[field]) else ""

        # Normalize for comparison
        if str(ui_val).strip() != str(db_val).strip():
          changes[field] = ui_val

    return changes

  def sync_ui_state(self, form, record):
    """
        The "Brain" of the reactive UI. 
        Compares UI to DB, sets Red Text, and toggles Save Button.
        """
    any_changes = False

    # We loop through the boxes wired in NameEmailPhone.__init__
    for box in form.boxes:
      field_name = box.tag # The database column name
      is_phone = any(k in field_name.lower() for k in self.phone_keywords)

      # 1. Format phone numbers as user types
      if is_phone:
        box.text = self.format_phone(box.text)

        # 2. Get UI value
      ui_val = str(box.text or "").strip()

      # 3. Get DB value safely (Handles LiveObjectProxy & None)
      try:
        if record is not None:
          # Accessing via [key] works for both Dicts and Anvil Rows
          raw_db_val = record[field_name]
          db_val = str(raw_db_val or "").strip()
        else:
          db_val = ""
      except Exception:
        db_val = ""

        # 4. Comparison Logic
      if is_phone:
        comp_ui = re.sub(r"\D", "", ui_val)
        comp_db = re.sub(r"\D", "", db_val)
      else:
        comp_ui = ui_val
        comp_db = db_val

      is_dirty = comp_ui != comp_db

      # 5. Apply Visuals (Using Blue/Bold for testing if Red is blocked by theme)
      if is_dirty:
        box.foreground = "red"
        box.italic = True
        any_changes = True
        # Log the mismatch to console for debugging
        print(f"DEBUG: {field_name} DIRTY -> UI: '{comp_ui}' | DB: '{comp_db}'")
      else:
        box.foreground = "black"
        box.italic = False

        # 6. Button Visibility
    if hasattr(form, 'save_button'):
      form.save_button.visible = any_changes

    if hasattr(form, 'clear_button'):
      # Clear button is always visible unless we want it hidden when form is empty
      pass

    return any_changes