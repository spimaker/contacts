import anvil.server
import re

FIELD_CONFIG = {
  'main_search': ['first_name', 'last_name', 'home_phone', 'mobile', 'home_email', 'home_city'],
  # ... other configs stay the same
}

class FieldHandler:
  def __init__(self):
    self.phone_keywords = ['phone', 'mobile', 'fax']

  def _get_db_val(self, record, field):
    """Single source of truth for safely getting DB values."""
    try:
      # Anvil Rows don't have .get(), so we use bracket access inside a try-block
      val = record[field] if (record and record[field]) else "" # Correct
      return str(val or "").strip()
    except:
      return ""

  def format_phone(self, text):
    if not text: return ""
    digits = re.sub(r"\D", "", text)
    return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}" if len(digits) == 10 else text

  def load_fields(self, form, record, config_key):
    for field in FIELD_CONFIG.get(config_key, []):
      box = getattr(form, f"{field}_box", None)
      if box:
        box.text = self._get_db_val(record, field)
        box.foreground = "black"
        box.italic = False
    self.sync_ui_state(form, record)

  def get_changed_data(self, form, record, config_key):
    """Simplified: Uses the safe helper to find changes."""
    changes = {}
    for field in FIELD_CONFIG.get(config_key, []):
      box = getattr(form, f"{field}_box", None)
      if box:
        ui_val = str(box.text or "").strip()
        if ui_val != self._get_db_val(record, field):
          changes[field] = ui_val
    return changes

  def sync_ui_state(self, form, record):
    """Unified comparison logic for visual feedback."""
    any_changes = False
    for box in form.boxes:
      field = box.tag
      ui_val = str(box.text or "").strip()
      db_val = self._get_db_val(record, field)

      # Phone normalization
      if any(k in field.lower() for k in self.phone_keywords):
        box.text = self.format_phone(box.text)
        is_dirty = re.sub(r"\D", "", ui_val) != re.sub(r"\D", "", db_val)
      else:
        is_dirty = ui_val != db_val

      box.foreground = "red" if is_dirty else "black"
      box.italic = is_dirty
      if is_dirty: any_changes = True

    if hasattr(form, 'save_button'):
      form.save_button.visible = any_changes
    return any_changes