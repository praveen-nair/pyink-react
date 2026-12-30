"""Widgets: higher-level components composed from the pyink-react core.

Like Ink, the core stays minimal (Box/Text/hooks) and richer controls live as
widgets on top. These add NO new dependencies and NO engine changes — each is
an ordinary component built from Box, Text, use_state, use_input and use_focus,
so they run anywhere the core runs (cmd, PowerShell, VS Code terminal, bash,
Linux).
"""

from __future__ import annotations

from .alert import Alert
from .badge import Badge
from .big_text import BigText
from .button import Button
from .clickable import Clickable
from .command_palette import CommandPaletteHandle, use_command_palette
from .confirm_input import ConfirmInput
from .dialog import DialogHandle, use_dialog
from .divider import Divider
from .filtered_select import FilteredSelect
from .form import Form
from .key_hint import KeyHint
from .code_diff import CodeDiff
from .chart import BarChart, Sparkline
from .image import Image
from .collapsible import Collapsible
from .grid import Grid
from .code_block import CodeBlock
from .gradient import Gradient
from .grouped_select import GroupedSelect
from .line import Line
from .link import Link
from .markdown import Markdown
from .multi_select import MultiSelect
from .password_input import PasswordInput
from .progress_bar import ProgressBar
from .scroll_view import ScrollView
from .select import Select
from .spinner import Spinner
from .status_message import StatusMessage
from .table import Table
from .tabs import Tabs
from .task_list import TaskList
from .text_area import TextArea
from .text_input import TextInput
from .toast import ToastHandle, use_toast
from .tree import Tree
from .use_clickable import use_clickable

__all__ = [
    "TextInput",
    "TextArea",
    "PasswordInput",
    "Select",
    "FilteredSelect",
    "GroupedSelect",
    "Form",
    "MultiSelect",
    "ConfirmInput",
    "Link",
    "Spinner",
    "ProgressBar",
    "Tabs",
    "Button",
    "Clickable",
    "Table",
    "ScrollView",
    "Badge",
    "StatusMessage",
    "Alert",
    "Divider",
    "Line",
    "BigText",
    "Gradient",
    "Markdown",
    "CodeBlock",
    "CodeDiff",
    "Sparkline",
    "BarChart",
    "Image",
    "Collapsible",
    "Grid",
    "KeyHint",
    "TaskList",
    "Tree",
    "use_clickable",
    "use_toast",
    "ToastHandle",
    "use_dialog",
    "DialogHandle",
    "use_command_palette",
    "CommandPaletteHandle",
]
