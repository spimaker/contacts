import anvil
import anvil.server
import re

FIELD_CONFIG = {
  'main_search': [
    'first_name', 'last_name', 'home_phone', 
    'mobile', 'home_email', 'home_city', 'company'
  ],
  'home_address': [
    'home_address_1', 'home_address_2', 
    'home_city', 'home_state', 'home_postal_code', 
    'home_country', 'home_phone', 'full_name'
  ],
  'contact_info': [
    'home_phone', 'mobile', 'workx_phone', 
    'home_email', 'work_email', 'website', 'fax', 'full_name', 'partner_email', 'partner_mobile'
  ],
  'family': [
    'spouse', 'partner', 'child_1', 'child_2', 
    'child_3', 'full_name'
  ],
  'summary_data': [
    'summary', 'info', 'tags', 'type', 'person_id', 
    'company_id', 'sequence', 'date_created', 'full_name'
  ],
  'work_address': [
    'company', 'work_address_1', 'work_address_2', 
    'work_city', 'work_state', 'work_postal_code', 
    'work_country', 'workx_phone', 'full_name'
  ],
  'email': [
    'first_name', 'last_name', 'full_name',
    'summary',
    'spouse', 'partner', 'child_1', 'child_2', 'child_3', 
    'home_phone', 'mobile', 'partner_mobile', 'workx_phone',
    'home_email', 'partner_email', 'work_email', 
    'home_address_1', 'home_address_2', 
    'home_city', 'home_state', 'home_postal_code', 
    'home_country', 
    'company',
    'work_address_1', 'work_address_2', 
    'work_city', 'work_state', 'work_postal_code', 
    'work_country', 
    'website', 'fax'
  ]
}

class FieldHandler:
  def __init__(self):
    self.phone_keywords = ['phone', 'mobile', 'fax']

  def wire_form(self, form, record, config_key, search_queries=None):
    import ButtonAction
    BA = ButtonAction.ButtonAction

    form.handler = self
    form.config_key = config_key
    form.current_selected_record = record
    form.last_search_queries = search_queries or {} 
    form.boxes = []

    # Wire the Navigation Buttons
    nav_map = {
      'home_address_button': 'HomeAddress',
      'contacts_button': 'ContactInfo',
      'work_address_button': 'WorkAddress',
      'family_button': 'Family',
      'summary_button': 'SummaryData'
    }

    for btn_name, target_form in nav_map.items():
      btn = getattr(form, btn_name, None)
      if btn:
        # Helper to capture the specific target_form for this button
        def make_click_handler(f, target):
          return lambda **e: BA.handle_nav(f, target)

        btn.set_event_handler('click', make_click_handler(form, target_form))
    
    # 1. Wire the Fields (using the helper to avoid lambda traps)
    fields = FIELD_CONFIG.get(config_key, [])
    for field in fields:
      box = getattr(form, f"{field}_box", None)
      if box:
        box.tag = field 
        form.boxes.append(box)

        def make_change_handler(f):
          return lambda **e: BA.handle_change(f)
        def make_lost_focus_handler(f, k):
          return lambda sender, **e: BA.handle_lost_focus(f, sender, k)

        box.set_event_handler('change', make_change_handler(form))
        box.set_event_handler('lost_focus', make_lost_focus_handler(form, config_key))

        # 2. Wire the Subform "Button Trio"
    if hasattr(form, 'save_button'):
      form.save_button.set_event_handler('click', lambda **e: BA.handle_save(form, config_key))

    if hasattr(form, 'reset_button'):
      form.reset_button.set_event_handler('click', lambda **e: BA.handle_reset(form, config_key))

    if hasattr(form, 'cancel_button'):
      form.cancel_button.set_event_handler('click', lambda **e: BA.handle_cancel(form))

      # 3. Initial Load and UI Sync
    self.load_fields(form, record, config_key)
    self.sync_ui_state(form, record)

    # 4. Handle the "Passport" on return to Search Form
    if config_key == 'main_search':
      # Load the Passenger (Record)
      if record:
        self.load_fields(form, record, config_key)

        # Unpack the Bags (Search Terms)
      if search_queries:
        for field, value in search_queries.items():
          box = getattr(form, f"{field}_box", None)
          if box:
            box.text = value

    # If search queries were passed back, put the text back in the boxes 
    # BUT DO NOT trigger the server call automatically.
    if search_queries:
      for field, value in search_queries.items():
        box = getattr(form, f"{field}_box", None)
        if box:
          box.text = value

  def toggle_save_button(self, form, visible):
    """Manually show or hide the save/undo buttons."""
    if hasattr(form, 'save_button'):
      form.save_button.visible = visible
    if hasattr(form, 'undo_button'):
      form.undo_button.visible = visible
    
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