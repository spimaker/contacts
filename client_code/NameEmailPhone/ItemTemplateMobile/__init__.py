from ._anvil_designer import ItemTemplateMobileTemplate
from anvil import *
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables

# Import the responsive dependency
from responsive import responsive as res


class ItemTemplateMobile(ItemTemplateMobileTemplate):
  def __init__(self, **properties):
    # 1. Initialize Anvil components
    self.init_components(**properties)

    # 2. Register for responsive updates
    res.forms.append(self)

    # 3. Apply initial layout
    if res.current_mode == "mobile":
      self.on_mobile()
    else:
      self.on_pc()

    # 4. Data Binding
    if self.item:
      self.first_name_display.text = self.item["first_name"] or ""
      self.last_name_display.text = self.item["last_name"] or ""
      self.home_email_display.text = self.item["home_email"] or ""
      self.mobile_display.text = self.item["mobile"] or ""

  def on_mobile(self):
    """Stacks all fields vertically in a specific order for mobile"""
    # 1. Hide labels/spacers
    self.label_1.visible = False
    self.label_2.visible = False
    self.label_3.visible = False

    parent = self.first_name_display.parent

    # 2. Desired order for mobile stacking
    comps = [
      self.first_name_display,
      self.last_name_display,
      self.home_email_display,
      self.mobile_display,
      self.select,  # Putting checkbox at the bottom on mobile
    ]

    for c in comps:
      c.remove_from_parent()
      parent.add_component(c)

  def on_pc(self):
    """Restores the 2-row grid for PC using explicit column settings"""
    self.label_1.visible = True
    self.label_2.visible = True
    self.label_3.visible = True

    parent = self.first_name_display.parent

    # 1. Clear all components to reset the container
    all_comps = [
      self.label_1,
      self.first_name_display,
      self.last_name_display,
      self.label_2,
      self.label_3,
      self.home_email_display,
      self.mobile_display,
      self.select,
    ]
    for c in all_comps:
      c.remove_from_parent()

      # 2. Re-insert Row 1
      # We use width=3 to give each of the 4 components equal space (12 / 4 = 3)
    parent.add_component(
      self.label_1, row="row1", col_spec={"grid_col": 0, "grid_width": 3}
    )
    parent.add_component(
      self.first_name_display, row="row1", col_spec={"grid_col": 3, "grid_width": 3}
    )
    parent.add_component(
      self.last_name_display, row="row1", col_spec={"grid_col": 6, "grid_width": 3}
    )
    parent.add_component(
      self.label_2, row="row1", col_spec={"grid_col": 9, "grid_width": 3}
    )

    # 3. Re-insert Row 2
    parent.add_component(
      self.label_3, row="row2", col_spec={"grid_col": 0, "grid_width": 3}
    )
    parent.add_component(
      self.home_email_display, row="row2", col_spec={"grid_col": 3, "grid_width": 3}
    )
    parent.add_component(
      self.mobile_display, row="row2", col_spec={"grid_col": 6, "grid_width": 3}
    )
    parent.add_component(
      self.select, row="row2", col_spec={"grid_col": 9, "grid_width": 3}
    )

  def select_checkbox_change(self, **event_args):
    """This handles the checkbox click event (fixes the warning)"""
    self.parent.raise_event(
      "x-select-record", record=self.item, sender_checkbox=self.select
    )
