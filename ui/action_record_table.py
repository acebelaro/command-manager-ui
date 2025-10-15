import copy
from enum import Enum
from typing import Callable, Dict, List, Optional
from PyQt6.QtWidgets import QWidget, QTableWidget
from PyQt6.QtGui import QKeySequence, QShortcut

from record.action import Action, ActionType
from ui.action_edit_modal import ActionEditModal
from ui.action_row import ActionRow, ActionRowCollection, ActionRowData, MoveDirection

UNSWAPPABLE_ACTION_TYPE = [
    ActionType.CHECK_IMAGE_ELSE,
    ActionType.CHECK_IMAGE_END,
    ActionType.CHECK_VARIABLE_ELSE,
    ActionType.CHECK_VARIABLE_END,
    ActionType.LOOP_END,
]

UNDELETABLE_ACTION_TYPE = [
    ActionType.CHECK_IMAGE_ELSE,
    ActionType.CHECK_IMAGE_END,
    ActionType.CHECK_VARIABLE_ELSE,
    ActionType.CHECK_VARIABLE_END,
    ActionType.LOOP_END,
]


class CopyOrCut(Enum):
    NONE = "NONE"
    COPY = "COPY"
    CUT = "CUT"


class CREATE_ROW_SOURCE(Enum):
    ADD = "add"
    SET = "set"
    COPY_CUT_PASTE = "copy_cut_paste"


class ActionRecordTable:

    def __init__(
        self,
        table: QWidget,
        action_modal_map: Dict[ActionType, ActionEditModal],
        updated: Callable[[], None],
    ):
        self._table = table
        self._action_modal_map = action_modal_map
        self._updated = updated

        self._action_row_collection = ActionRowCollection(
            table=table,
        )
        self._clipboard_action: Optional[Action] = None
        self._copy_or_cut: CopyOrCut = CopyOrCut.NONE

        copy_shortcut = QShortcut(QKeySequence("Ctrl+C"), table)
        copy_shortcut.activated.connect(self._set_selected_rows_to_copy_clipboard)

        cut_shortcut = QShortcut(QKeySequence("Ctrl+X"), table)
        cut_shortcut.activated.connect(self._set_selected_rows_to_cut_clipboard)

        paste_copy_shortcut = QShortcut(QKeySequence("Ctrl+V"), table)
        paste_copy_shortcut.activated.connect(self._paste_clipboard_rows)

    @property
    def table(self) -> QTableWidget:
        return self._table

    @property
    def actions(self) -> List[Action]:
        return self._action_row_collection.actions

    def clear(self):
        if self._action_row_collection.row_count > 0:
            self._action_row_collection.clear()
            self._updated()

    def set_actions(self, actions: List[Action]):
        for action in actions:
            insert_row = self._action_row_collection.row_count
            self._create_and_display_action_row(
                insert_row=insert_row,
                action=action,
                parent=action.parent,
                source=CREATE_ROW_SOURCE.SET,
            )
        ActionRecordTable._print_all_actions(actions=actions)

    def add_action(self, action: Action):

        selected_rows = self._action_row_collection.get_selected_rows()
        selected_row_count = len(selected_rows)

        parent = None
        insert_sibling = None
        insert_row = 0
        if selected_row_count == 1:
            parent_row = selected_rows[0]
            parent = self._action_row_collection.get_action_at_index(parent_row)
            insert_sibling = parent
            if not parent.accepts_child:
                if parent.parent and parent.parent.accepts_child:
                    parent = parent.parent
                else:
                    parent = None
            insert_row = parent_row + 1
        else:
            insert_row = self._action_row_collection.row_count

        if parent:
            action.set_parent(parent=parent)
            parent.add_child(action=action, insert_sibling=insert_sibling)

        self._create_and_display_action_row(
            insert_row=insert_row,
            action=action,
            parent=parent,
            source=CREATE_ROW_SOURCE.ADD,
        )
        ActionRecordTable._print_all_actions(actions=self.actions)
        self._updated()

    def _create_and_display_action_row(
        self,
        insert_row: int,
        action: Action,
        parent: Action,
        source: CREATE_ROW_SOURCE,
    ) -> int:
        print(
            f"Inserting {action.create_description_text()} at row {insert_row} [{action.enabled}]"
        )

        enabled = True
        if source == CREATE_ROW_SOURCE.COPY_CUT_PASTE:
            enabled = action.enabled
        elif source == CREATE_ROW_SOURCE.ADD and parent:
            enabled = parent.enabled
        elif source == CREATE_ROW_SOURCE.SET:
            enabled = action.enabled

        action_row = self._create_action_row(action=action, enabled=enabled)
        self._action_row_collection.add_action_at_index(
            row=insert_row, action_row=action_row
        )
        insert_row = insert_row + 1

        if action.has_children:
            for child_action in action.children:
                insert_row = self._create_and_display_action_row(
                    insert_row=insert_row,
                    action=child_action,
                    parent=action,
                    source=source,
                )

        if action.has_sub_actions:
            for sub_action in action.sub_actions:
                insert_row = self._create_and_display_action_row(
                    insert_row=insert_row,
                    action=sub_action,
                    parent=parent,
                    source=source,
                )

        return insert_row

    def _create_action_row(self, action: Action, enabled: bool) -> ActionRow:

        edit_modal = None
        if action.type in self._action_modal_map:
            edit_modal = self._action_modal_map[action.type]

        move = self._move_action_row
        delete_action = self._delete_action_callback
        if action.type in UNSWAPPABLE_ACTION_TYPE:
            move = None
        if action.type in UNDELETABLE_ACTION_TYPE:
            delete_action = None

        action_row = ActionRow(
            action=action,
            edit_modal=edit_modal,
            move=move,
            enable_updated=self._action_enable_updated,
            clear_selection=self._action_row_collection.clear_selection,
            delete_action=delete_action,
            on_edit_completed=self._action_edited,
        )
        action_row.set_enabled(enabled=enabled)

        return action_row

    def _action_enable_updated(self, action: Action, enabled: bool):
        # check if parent is disabled
        if action.parent:
            parent: Action = action.parent
            if parent.is_sub_action:
                parent = parent.main
            parent_enabled = self._action_row_collection.is_action_row_enabled(
                action=parent
            )
            if parent_enabled == False and enabled:
                self._action_row_collection.set_enable_of_action_row(
                    action=action, enabled=False
                )
                return

        self._updated()

        # update enable sub actions and children
        main_action = action
        if action.is_sub_action:
            main_action = action.main
        action_row_data = self._action_row_collection.get_action_row_data_of_action(
            action=main_action
        )
        if action_row_data:
            row_adjust = 1
            while row_adjust < action_row_data.row_count:
                self._action_row_collection.set_enable_of_action_row_by_index(
                    row_index=action_row_data.row_index + row_adjust, enabled=enabled
                )
                row_adjust = row_adjust + 1

    def _action_edited(self, action: Action):
        self._updated()
        ActionRecordTable._print_all_actions(actions=self.actions)

    def _move_action_row(self, action: Action, move_direction: MoveDirection):
        target_action_row_data = (
            self._action_row_collection.get_head_action_row_data_of_action(
                action=action
            )
        )
        if target_action_row_data:
            upper_action_row_data = None
            lower_action_row_data = None
            if move_direction == MoveDirection.UP:
                swap_index = target_action_row_data.row_index - 1
                upper_action_row_data = (
                    self._action_row_collection.get_head_action_row_data_by_index(
                        row_index=swap_index
                    )
                )
                if upper_action_row_data:
                    lower_action_row_data = target_action_row_data
            elif move_direction == MoveDirection.DOWN:
                swap_index = (
                    target_action_row_data.row_index + target_action_row_data.row_count
                )
                lower_action_row_data = (
                    self._action_row_collection.get_head_action_row_data_by_index(
                        row_index=swap_index
                    )
                )
                if lower_action_row_data:
                    upper_action_row_data = target_action_row_data
            if upper_action_row_data and lower_action_row_data:
                is_swapped = self._swap_action_rows(
                    upper_action_row_data=upper_action_row_data,
                    lower_action_row_data=lower_action_row_data,
                )
                if is_swapped:
                    self._updated()

    def _delete_action_callback(self, action: Action):
        self._action_row_collection.delete_action(action=action)
        self._updated()
        ActionRecordTable._print_all_actions(actions=self.actions)

    def _swap_action_rows(
        self,
        upper_action_row_data: ActionRowData,
        lower_action_row_data: ActionRowData,
    ) -> bool:
        res = False
        upper_action = upper_action_row_data.head_action
        lower_action = lower_action_row_data.head_action
        if upper_action.parent is None and lower_action.parent is None:
            self._swap_root_action_rows(
                upper_action_row_data=upper_action_row_data,
                lower_action_row_data=lower_action_row_data,
            )
            res = True
        elif (
            upper_action.parent
            and lower_action.parent
            and upper_action.parent.id == lower_action.parent.id
        ):
            common_parent: Action = upper_action.parent
            self._swap_child_action_rows(
                common_parent=common_parent,
                lower_action_row_data=lower_action_row_data,
                upper_action_row_data=upper_action_row_data,
            )
            res = True
        else:
            print("Actions cannot be swapped")
        if res:
            ActionRecordTable._print_all_actions(actions=self.actions)
        return res

    def _swap_root_action_rows(
        self,
        upper_action_row_data: ActionRowData,
        lower_action_row_data: ActionRowData,
    ):
        # root actions can be swapped
        action1_str = upper_action_row_data.head_action.create_description_text()
        action2_str = upper_action_row_data.head_action.create_description_text()
        print(f"Swapping root actions [{action1_str}] x [{action2_str}]")

        removed_actions: List[Action] = []
        row_adjust = 0
        while row_adjust < lower_action_row_data.row_count:
            row_enabled = self._action_row_collection.is_action_at_row_index_enabled(
                row_index=lower_action_row_data.row_index
            )
            removed_action = self._action_row_collection.remove_action_row_at_index(
                row_index=lower_action_row_data.row_index,
                delete_action_resources=False,
            )
            if (
                removed_action
                and removed_action.parent is None
                and removed_action.is_head
            ):
                removed_actions.append(removed_action)
            row_adjust = row_adjust + 1

        # insert at row index
        for removed_action in removed_actions:
            self._create_and_display_action_row(
                insert_row=upper_action_row_data.row_index,
                action=removed_action,
                parent=removed_action.parent,
                source=CREATE_ROW_SOURCE.COPY_CUT_PASTE,
            )

    def _swap_child_action_rows(
        self,
        common_parent: Action,
        upper_action_row_data: ActionRowData,
        lower_action_row_data: ActionRowData,
    ):
        action1_str = upper_action_row_data.head_action.create_description_text()
        action2_str = upper_action_row_data.head_action.create_description_text()
        print(f"Swapping child actions [{action1_str}] x [{action2_str}]")

        removed_actions: List[Action] = []
        row_adjust = 0
        while row_adjust < lower_action_row_data.row_count:
            row_enabled = self._action_row_collection.is_action_at_row_index_enabled(
                row_index=lower_action_row_data.row_index
            )
            removed_action = self._action_row_collection.remove_action_row_at_index(
                row_index=lower_action_row_data.row_index,
                delete_action_resources=False,
            )
            if (
                removed_action
                and removed_action.parent
                and removed_action.parent.id == common_parent.id
                and removed_action.is_head
            ):
                removed_actions.append(removed_action)
            row_adjust = row_adjust + 1

        # insert at row index
        for removed_action in removed_actions:
            self._create_and_display_action_row(
                insert_row=upper_action_row_data.row_index,
                action=removed_action,
                parent=removed_action.parent,
                source=CREATE_ROW_SOURCE.COPY_CUT_PASTE,
            )

        common_parent.swap_child_actions(
            child_action1_id=upper_action_row_data.head_action.id,
            child_action2_id=lower_action_row_data.head_action.id,
        )

    def _set_selected_rows_to_copy_clipboard(self):
        selected_rows = self._action_row_collection.get_selected_rows()
        if len(selected_rows) > 0:
            row_index = selected_rows[0]
            action_at_index = self._action_row_collection.get_action_at_index(
                row_index=row_index
            )
            if action_at_index and action_at_index.is_head:
                self._copy_or_cut = CopyOrCut.COPY
                self._clipboard_action = action_at_index
                print(
                    f"Copying action {self._clipboard_action.create_description_text()}"
                )
            else:
                self._clipboard_action = None

    def _set_selected_rows_to_cut_clipboard(self):
        selected_rows = self._action_row_collection.get_selected_rows()
        if len(selected_rows) > 0:
            row_index = selected_rows[0]
            action_at_index = self._action_row_collection.get_action_at_index(
                row_index=row_index
            )
            if action_at_index.is_head:
                self._copy_or_cut = CopyOrCut.CUT
                self._clipboard_action = action_at_index
                print(
                    f"Cutting action {self._clipboard_action.create_description_text()}"
                )
            else:
                self._clipboard_action = None

    def _paste_clipboard_rows(self):
        if self._clipboard_action and self._copy_or_cut != CopyOrCut.NONE:
            selected_rows = self._action_row_collection.get_selected_rows()
            if len(selected_rows) > 0:
                has_update = False
                old_clipboard_action = copy.deepcopy(self._clipboard_action)
                row_index = selected_rows[0]
                action_at_current_index = (
                    self._action_row_collection.get_action_at_index(row_index=row_index)
                )
                if action_at_current_index and action_at_current_index.accepts_child:
                    self._paste_as_new_child(
                        action_at_current_index=action_at_current_index,
                        row_index=row_index,
                    )
                    has_update = True
                else:
                    has_update = self._paste_on_same_level(
                        action_at_current_index=action_at_current_index,
                        row_index=row_index,
                    )

                if has_update:
                    print(
                        f"{self._copy_or_cut.value} {self._clipboard_action.create_description_text()} at {action_at_current_index.create_description_text()}"
                    )
                    if self._copy_or_cut == CopyOrCut.CUT:
                        # delete clipboard action in table
                        # NOTE: it is possible that it is already deleted
                        #       from previous CUT+PASTE action
                        #       check first if existing
                        row_index_of_clipboard_action = (
                            self._action_row_collection.get_row_index_of_action(
                                action=self._clipboard_action
                            )
                        )
                        if row_index_of_clipboard_action != -1:
                            self._action_row_collection.delete_action(
                                action=self._clipboard_action
                            )

                    # update clipboard action to avoid copying of children on next paste
                    self._clipboard_action = old_clipboard_action

                    ActionRecordTable._print_all_actions(actions=self.actions)
                    self._updated()
            else:
                self.add_action(action=self._clipboard_action)

    def _paste_as_new_child(self, action_at_current_index: Action, row_index: int):
        print(
            f">>> Copy/Cut as child of {action_at_current_index.create_description_text()}"
        )
        action_copy = copy.deepcopy(self._clipboard_action)
        action_at_current_index.add_child(
            action=action_copy, insert_sibling=action_at_current_index
        )
        action_copy.set_parent(parent=action_at_current_index)

        self._create_and_display_action_row(
            insert_row=row_index + 1,
            action=action_copy,
            parent=action_at_current_index,
            source=CREATE_ROW_SOURCE.COPY_CUT_PASTE,
        )

    def _paste_on_same_level(
        self, action_at_current_index: Action, row_index: int
    ) -> bool:
        has_update = False
        main_action = action_at_current_index
        if main_action.is_sub_action:
            main_action = main_action.main
        action_row_data = self._action_row_collection.get_action_row_data_of_action(
            action=main_action
        )
        if action_row_data:
            print(action_row_data)
            action_copy = copy.deepcopy(self._clipboard_action)
            insert_row = action_row_data.row_index + action_row_data.row_count

            # get parent of action in 'insert_row'
            insert_row_action_parent = self._action_row_collection.get_action_at_index(
                row_index=row_index
            )

            if insert_row_action_parent.is_sub_action:
                insert_row_action_parent = insert_row_action_parent.main

            if insert_row_action_parent.parent:
                action_copy.set_parent(parent=insert_row_action_parent.parent)
                insert_row_action_parent.parent.add_child(
                    action_copy, action_at_current_index
                )

            self._create_and_display_action_row(
                insert_row=insert_row,
                action=action_copy,
                parent=insert_row_action_parent.parent,
                source=CREATE_ROW_SOURCE.COPY_CUT_PASTE,
            )
            has_update = True
        return has_update

    @staticmethod
    def _print_all_actions(actions: List[Action]):
        print("======================== Start of actions ========================")
        for action in actions:
            ActionRecordTable._print_action(level=0, action=action)
        print("======================== End of actions ========================")

    @staticmethod
    def _print_action(level: int, action: Action):
        space = "    " * level
        print(f" {space}{action.create_description_text()}")
        if action.has_children:
            for child_action in action.children:
                ActionRecordTable._print_action(level=level + 1, action=child_action)
        if action.has_sub_actions:
            for sub_action in action.sub_actions:
                ActionRecordTable._print_action(level=level, action=sub_action)
