import anvil.server

# THE LISTS - Centralized Registry
FIELD_CONFIG = {
  'home_address': ['home_address_1', 'home_address_2', 'home_city', 'home_state', 'home_postal_code', 'home_country', 'home_phone'],
  'company_address': ['company_address_1', 'company_address_2', 'company_city', 'company_state', 'company_postal_code', 'company_country', 'company_phone'],
  'family': ['spouse', 'partner', 'child_1', 'child_2', 'child_3'],
  'contact_info': ['home_email', 'home_phone', 'mobile', 'fax', 'work_email', 'work_phone'],
  'summary_data': ['summary', 'info', 'tags', 'type'],
  'main_search': ['first_name', 'last_name', 'home_phone', 'mobile', 'home_email', 'home_city']
}

class FieldHandler:
  """The engine that processes field lists and updates UI components."""

  def load_fields(self, form, record, list_name):
    """Finds components by name and fills them with data."""
    form.field_list = FIELD_CONFIG.get(list_name, [])
    form.boxes = []

    for field in form.field_list:
      # Dynamically gets self.field_name_box from the form
      try:
        box = getattr(form, f"{field}_box")
        box.tag = field
        box.text = record[field] if record else ""
        form.boxes.append(box)
      except AttributeError:
        print(f"Warning: Component {field}_box not found on form.")

  def sync_ui_state(self, form, record):
    """Highlights changed fields in red/italic."""
    for box in form.boxes:
      db_val = record[box.tag] if record else ""
      is_dirty = box.text != (db_val or "")
      box.foreground = "red" if is_dirty else ""
      box.italic = is_dirty

    if hasattr(form, 'save_button'):
      form.save_button.visible = any(b.foreground == "red" for b in form.boxes)

  def get_changed_data(self, form):
    """Returns a dictionary of modified fields for the database update."""
    return {b.tag: b.text for b in form.boxes if b.foreground == "red"}