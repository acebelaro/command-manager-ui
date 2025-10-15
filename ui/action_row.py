from enum import Enum
from typing import Callable, List, NamedTuple
from PyQt6.QtWidgets import QWidget, QDialog, QVBoxLayout
from PyQt6.QtGui import QMouseEvent

from record.action import Action
from ui.action_edit_modal import ActionEditModal
from ui.qt.action_row import Ui_ActionRow


class MoveDirection(Enum):
    UP = "up"
    DOWN = "down"


class ActionRow(QWidget):

    def __init__(
        self,
        action: Action,
        edit_modal: ActionEditModal,
        move: Callable[[Action, MoveDirection], None],
        enable_updated: Callable[[Action, bool], None],
        clear_selection: Callable[[], None],
        delete_action: Callable[[Action], None],
        on_edit_completed: Callable[[Action], None],
    ):
        super().__init__()

        self._ui = Ui_ActionRow()
        self._ui.setupUi(self)

        self._action = action
        self._edit_modal = edit_modal
        self._is_selected = False
        self._move = move
        self._enable_updated = enable_updated
        self._clear_selection = clear_selection
        self._delete_action = delete_action
        self._on_edit_completed = on_edit_completed

        self._check_enable = self._ui.checkEnable
        self._label_name = self._ui.labelDescription
        self._label_delay = self._ui.labelDelay
        self._btn_move_down = self._ui.btnMoveDown
        self._btn_move_up = self._ui.btnMoveUp
        self._btn_edit = self._ui.btnEdit
        self._btn_delete = self._ui.btnDelete

        self.setFixedHeight(40)
        self.setContentsMargins(0, 0, 0, 0)

        self.setObjectName("actionRow")
        self.setStyleSheet(
            """
#actionRow {
    border: 1px solid gray;
}

.action-row-selected {
    background-color: red;
}
    """
        )

        self._check_enable.clicked.connect(self._enable_check_toggled)

        if self._action.is_head == False:
            self._check_enable.setEnabled(False)

        if self._move:
            self._btn_move_down.clicked.connect(self._move_down)
            self._btn_move_up.clicked.connect(self._move_up)
        else:
            self._btn_move_down.setEnabled(False)
            self._btn_move_up.setEnabled(False)

        if self._edit_modal:
            self._btn_edit.clicked.connect(self._open_edit)
        else:
            self._btn_edit.setEnabled(False)

        if self._delete_action:
            self._btn_delete.clicked.connect(self._delete_clicked)
        else:
            self._btn_delete.setEnabled(False)

        self._check_enable.setChecked(action.enabled)
        self._set_texts()
        self._update_property()

    @property
    def action(self) -> Action:
        return self._action

    @property
    def is_enabled(self) -> bool:
        return self._check_enable.isChecked()

    @property
    def is_selected(self) -> bool:
        return self._is_selected

    def set_enabled(self, enabled: bool):
        self._check_enable.setChecked(enabled)
        self._update_property()

    def set_selected(self, selected: bool):
        self._is_selected = selected
        self._update_property()

    def mousePressEvent(self, event: QMouseEvent):
        new_select = not self._is_selected
        self._clear_selection()
        self._is_selected = new_select
        self._update_property()

    def mouseDoubleClickEvent(self, event: QMouseEvent):
        self._open_edit()

    def _update_property(self):

        class_str = ""
        if self._is_selected:
            if self.is_enabled:
                class_str = "action-row-selected-enabled"
            else:
                class_str = "action-row-selected-disabled"
        else:
            if self.is_enabled:
                class_str = ""
            else:
                class_str = "action-row-disabled"

        self._ui.grpColEnable.setProperty("class", class_str)
        self._ui.grpColDescription.setProperty("class", class_str)
        self._ui.grpColDelay.setProperty("class", class_str)
        self._ui.grpColButtons.setProperty("class", class_str)

        self.setStyleSheet(
            """
    #actionRow {
        border: 1px solid gray;
    }

    .action-row-selected-enabled {
        background-color: #0ec0e8;
    }

    .action-row-selected-disabled {
        background-color: #1a5bc7;
    }

    .action-row-disabled {
        background-color: #8391a8;
    }
"""
        )

    def _set_texts(self):
        name = self._action.create_description_text()
        level = self._get_level()
        space = "      " * level
        name = f"{space}{name}"
        self._label_name.setText(name)
        self._label_delay.setText(f"{self._action.delay_ms}")

    def _open_edit(self):
        if self._edit_modal:
            self._edit_modal.load_action(action=self._action)
            result = self._edit_modal.exec()
            if result == QDialog.DialogCode.Accepted:
                id = self._action.id
                parent: Action = self._action.parent
                self._action = self._edit_modal.get_action()
                if parent:
                    parent.update_child_with_id(id, self._action)
                self._set_texts()
                self._on_edit_completed(self._action)

    def _delete_clicked(self):
        self._delete_action(self._action)

    def _get_level(self) -> int:
        level = 0
        current_action = self._action
        while current_action:
            if current_action.is_sub_action:
                # sub action has no parent, use main
                current_action = current_action.main
            if current_action:
                level = level + 1
                current_action = current_action.parent
        return level

    def _enable_check_toggled(self):
        self._update_property()
        self._action.enabled = self.is_enabled
        self._enable_updated(self.action, self.is_enabled)

    def _move_down(self):
        self._move(self._action, MoveDirection.DOWN)

    def _move_up(self):
        self._move(self._action, MoveDirection.UP)


class ActionRowData(NamedTuple):
    head_action: Action
    row_index: int
    row_count: int


class ActionRowCollection:

    def __init__(
        self,
        table: QWidget,
    ):
        self._table = table
        self._action_rows: List[ActionRow] = []

        self._table_layout = QVBoxLayout()
        self._table_layout.addStretch()
        self._table_layout.setContentsMargins(0, 0, 0, 0)
        self._table_layout.setSpacing(0)
        self._table.setLayout(self._table_layout)

    @property
    def actions(self) -> List[Action]:
        return [
            r.action
            for r in self._action_rows
            if r.action.parent is None and r.action.is_sub_action == False
        ]

    @property
    def row_count(self) -> int:
        return len(self._action_rows)

    def add_action_at_index(self, row: int, action_row: ActionRow):
        self._table_layout.insertWidget(row, action_row)
        self._action_rows.insert(row, action_row)

    def delete_action(self, action: Action):

        if action.has_sub_actions:
            for sub_action in action.sub_actions:
                self.delete_action(action=sub_action)

        if action.has_children:
            self._delete_children(action=action)

        row_index = self.get_row_index_of_action(action=action)
        if row_index != -1:
            print(f"Deleting {action.create_description_text()}")
            if action.parent:
                action.parent.remove_child(action=action)
            self.remove_action_row_at_index(row_index=row_index)

    def _delete_children(self, action: Action):
        children_action_ids = [a.id for a in action.children]
        for children_action_id in children_action_ids:
            child_action = next(
                (
                    c.action
                    for c in self._action_rows
                    if c.action.id == children_action_id
                ),
                None,
            )
            if child_action:
                print(f"Deleting from parent {child_action.create_description_text()}")
                self.delete_action(action=child_action)

    def remove_action_row_at_index(
        self, row_index: int, delete_action_resources=True
    ) -> Action:
        removed_action = None
        if len(self._action_rows) > row_index and row_index >= 0:
            action_row = self._action_rows[row_index]
            removed_action = action_row.action
            if delete_action_resources:
                removed_action.delete_action_resources()
            del self._action_rows[row_index]
            self._delete_action_row_widget(action_row=action_row)
        return removed_action

    def clear(self):
        if self.row_count > 0:
            for action_row in self._action_rows:
                self._delete_action_row_widget(action_row=action_row)
            self._action_rows.clear()

    def get_action_at_index(self, row_index: int) -> Action:
        if row_index >= 0 and self.row_count > row_index:
            return self._action_rows[row_index].action
        return None

    def get_row_index_of_action(self, action: Action) -> int:
        index = 0
        while index < self.row_count:
            if action.id == self._action_rows[index].action.id:
                return index
            index = index + 1
        return -1

    def get_selected_rows(self) -> List[int]:
        index = 0
        selected_rows: List[int] = []
        for action_row in self._action_rows:
            if action_row.is_selected:
                selected_rows.append(index)
            index = index + 1
        return selected_rows

    def get_action_row_data_of_action(self, action: Action) -> ActionRowData:
        action_row_data = None
        row_index = self.get_row_index_of_action(action=action)
        if row_index != -1:
            if action.has_sub_actions:
                tail_row_index = self.get_row_index_of_action(action=action.tail)
                if tail_row_index != -1:
                    action_row_data = ActionRowData(
                        head_action=action,
                        row_index=row_index,
                        row_count=tail_row_index - row_index + 1,
                    )
            else:
                action_row_data = ActionRowData(
                    head_action=action,
                    row_index=row_index,
                    row_count=1,
                )
        return action_row_data

    def get_head_action_row_data_of_action(self, action: Action) -> ActionRowData:
        row_index = self.get_row_index_of_action(action=action)
        return self.get_head_action_row_data_by_index(row_index=row_index)

    def get_head_action_row_data_by_index(self, row_index: int) -> ActionRowData:
        action_row_data = None
        if row_index >= 0 and row_index < len(self._action_rows):
            action_at_index = self._action_rows[row_index].action

            main_action = action_at_index
            if action_at_index.is_sub_action:
                # the main action is in another row
                main_action = action_at_index.main

            action_row_data = self.get_action_row_data_of_action(action=main_action)
        return action_row_data

    def is_action_row_enabled(self, action: Action) -> bool:
        row_index = self.get_row_index_of_action(action=action)
        return self.is_action_at_row_index_enabled(row_index=row_index)

    def is_action_at_row_index_enabled(self, row_index: int) -> bool:
        enabled = False
        if row_index >= 0 and row_index < len(self._action_rows):
            enabled = self._action_rows[row_index].is_enabled
        return enabled

    def set_enable_of_action_row(self, action: Action, enabled: bool):
        row_index = self.get_row_index_of_action(action=action)
        self.set_enable_of_action_row_by_index(row_index=row_index, enabled=enabled)

    def set_enable_of_action_row_by_index(self, row_index: int, enabled: bool):
        if row_index >= 0 and row_index < len(self._action_rows):
            self._action_rows[row_index].action.enabled = enabled
            self._action_rows[row_index].set_enabled(enabled=enabled)

    def clear_selection(self):
        for action_row in self._action_rows:
            if action_row.is_selected:
                action_row.set_selected(selected=False)

    def _delete_action_row_widget(self, action_row: ActionRow):
        self._table_layout.removeWidget(action_row)
        action_row.setParent(None)
        action_row.deleteLater()
