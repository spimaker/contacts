import anvil.server
import re

FIELD_CONFIG = {
  'home_address': ['home_address_1', 'home_address_2', 'home_city', 'home_state', 'home_postal_code', 'home_country', 'home_phone'],
  'work_address': ['company','work_address_1', 'work_address_2', 'work_city', 'work_state', 'work_postal_code', 'work_country', 'workx_phone'],
  'family': ['spouse', 'partner', 'child_1', 'child_2', 'child_3'],
  'contact_info': ['home_email', 'home_phone', 'mobile', 'fax', 'work_email', 'workx_phone'],
  'summary_data': ['summary', 'info', 'tags', 'type'],
  'main_search': ['first_name', 'last_name', 'home_phone', 'mobile', 'home_email', 'home_city']
}

class FieldHandler:
  def __init__(self):
    self.phone_keywords = ['phone', 'mobile', 'fax', 'workx']

  #
  # format phone
  #
  def format_phone(self, text):
    if not text: return ""
    digits = re.sub(r"\D", "", str(text))
    length = len(digits)
    if length < 10: return digits
    area, prefix, line = digits[0:3], digits[3:6], digits[6:10]
    ext = digits[10:]
    formatted = f"({area}) {prefix}-{line}"
    return f"{formatted} x{ext}" if ext else formatted

  #
  # load fields
  #
  def load_fields(self, form, record, config_key):
    fields = FIELD_CONFIG[config_key]
    form.boxes = []
    for field in fields:
      box = getattr(form, f"{field}_box")
      box.tag = field 
      val = record[field] if record else ""
      if any(k in field.lower() for k in self.phone_keywords):
        box.text = self.format_phone(val)
      else:
        box.text = val
      form.boxes.append(box)

  #
  # get changed data
  #
  def get_changed_data(self, form, record, config_key):
    field_list = FIELD_CONFIG.get(config_key, [])
    changes = {}

    # If record is None, we treat every box as a potential change
    for field in field_list:
      box = getattr(form, f"{field}_box", None)
      if box:
        # If new record, take anything not empty. 
        # If existing, compare against DB value.
        if record is None:
          if box.text and str(box.text).strip():
            changes[field] = box.text
        else:
          if self.format_and_compare(box, record[field]):
            changes[field] = box.text

        # Always ensure full_name is updated if first/last names exist
    first = changes.get('first_name') or (record['first_name'] if record else "")
    last = changes.get('last_name') or (record['last_name'] if record else "")
    if first or last:
      changes['full_name'] = f"{first} {last}".strip()

    return changes

    
  #
  # sync ui state
  #
  def sync_ui_state(self, form, record):
    any_changes = False
    # Use the form's boxes list we established earlier
    for box in form.boxes:
      field_name = box.tag.lower()
      is_phone = any(k in field_name for k in self.phone_keywords)

      if is_phone:
        box.text = self.format_phone(box.text)

      current_val = box.text if box.text else ""

      # LOGIC UPDATE: If record exists, get its value. If not, db_val is empty string.
      db_val = record[box.tag] if (record and record[box.tag]) else ""

      if is_phone:
        comp_current = re.sub(r"\D", "", str(current_val))
        comp_db = re.sub(r"\D", "", str(db_val))
      else:
        comp_current = str(current_val).strip()
        comp_db = str(db_val).strip()

      # If record is None and box has text, is_dirty becomes True
      # Use this for a safer comparison
      is_dirty = str(comp_current or "").strip() != str(comp_db or "").strip()

      box.foreground = "red" if is_dirty else "black"
      box.italic = is_dirty
      if is_dirty: any_changes = True

    # Button Visibility Logic
    if hasattr(form, 'save_button'):
      form.save_button.visible = any_changes
    if hasattr(form, 'reset_button'):
      form.reset_button.visible = any_changes

    # Update Cancel Button Color
    if hasattr(form, 'cancel_button'):
      form.cancel_button.foreground = "red" if any_changes else "black"
  #
  # format and compare (Single Box)
  #
  def format_and_compare(self, form, box, config_key):
    """
    Checks a single box against the database when it loses focus.
    Turns text RED if changed, BLACK if it matches the DB.
    """
    record = getattr(form, 'current_selected_record', None)
    if not record:
      return

    field_name = box.tag.lower()
    is_phone = any(k in field_name for k in self.phone_keywords)

    # 1. Format if it's a phone number
    if is_phone:
      box.text = self.format_phone(box.text)

    # 2. Prepare values for comparison
    current_val = box.text if box.text else ""
    db_val = record[box.tag] if (record and record[box.tag]) else ""

    if is_phone:
      comp_current = re.sub(r"\D", "", str(current_val))
      comp_db = re.sub(r"\D", "", str(db_val))
    else:
      comp_current = str(current_val).strip()
      comp_db = str(db_val).strip()

    # 3. Set visual state
    is_dirty = comp_current != comp_db
    box.foreground = "red" if is_dirty else "black"
    box.italic = is_dirty

    # 4. Optional: Update Save Button visibility based on ALL boxes
    if hasattr(form, 'save_button'):
      # We check if ANY box in the form is currently red
      any_red = any(b.foreground == "red" for b in getattr(form, 'boxes', []))
      form.save_button.visible = any_red