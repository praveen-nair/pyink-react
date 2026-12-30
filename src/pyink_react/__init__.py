"""pyink-react: React for interactive command-line apps, in Python.

It starts as a port of Ink (https://github.com/vadimdemedes/ink), with the
same component model, hooks and Flexbox-style layout, mapped to Python with
snake_case names, keyword arguments and positional children in place of JSX,
and already adds more widgets than Ink ships and takes it beyond Ink.
"""

from __future__ import annotations

from .components import (
    Box,
    ErrorBoundary,
    Newline,
    Spacer,
    Static,
    Text,
    Transform,
)
from .hooks import (
    use_app,
    use_box_metrics,
    use_effect,
    use_focus,
    use_focus_manager,
    use_input,
    use_mouse,
    use_overlay,
    use_state,
    use_stderr,
    use_stdin,
    use_stdout,
    use_terminal_size,
    use_theme,
    use_zone,
)
from .key import Key
from .metrics import Metrics, Size, get_screen_size, measure_element
from .mouse import (
    MOUSE_LEFT,
    MOUSE_MIDDLE,
    MOUSE_MOVE,
    MOUSE_NONE,
    MOUSE_PRESS,
    MOUSE_RELEASE,
    MOUSE_RIGHT,
    MOUSE_SCROLL,
    MouseEvent,
)
from .render import render
from .render_to_string import render_to_string
from .screen import enable_mouse, set_alternate_screen
from .theme import (
    DEFAULT,
    HIGH_CONTRAST,
    MONO,
    Theme,
    current_theme,
    get_theme,
    set_theme,
)
from .timers import clear_interval, clear_timeout, set_interval, set_timeout
from .widgets import (
    Alert,
    Badge,
    BigText,
    Button,
    Clickable,
    ConfirmInput,
    Divider,
    FilteredSelect,
    Form,
    Gradient,
    GroupedSelect,
    Line,
    Link,
    CodeBlock,
    CodeDiff,
    BarChart,
    Sparkline,
    Image,
    Collapsible,
    Grid,
    KeyHint,
    Markdown,
    MultiSelect,
    PasswordInput,
    ProgressBar,
    ScrollView,
    Select,
    Spinner,
    StatusMessage,
    Table,
    Tabs,
    TaskList,
    TextArea,
    TextInput,
    Tree,
    use_command_palette,
    use_dialog,
    use_toast,
)

from importlib.metadata import PackageNotFoundError, version as _version

try:
    __version__ = _version("pyink-react")
except PackageNotFoundError:  # running from source, not installed
    __version__ = "0.0.0+unknown"

__all__ = [
    # components
    "Box",
    "Text",
    "Static",
    "Transform",
    "Newline",
    "Spacer",
    "ErrorBoundary",
    # key model
    "Key",
    # mouse model
    "MouseEvent",
    "MOUSE_PRESS",
    "MOUSE_RELEASE",
    "MOUSE_MOVE",
    "MOUSE_SCROLL",
    "MOUSE_LEFT",
    "MOUSE_MIDDLE",
    "MOUSE_RIGHT",
    "MOUSE_NONE",
    # hooks
    "use_state",
    "use_effect",
    "use_input",
    "use_mouse",
    "use_zone",
    "use_box_metrics",
    "measure_element",
    "Metrics",
    "Size",
    "get_screen_size",
    "use_app",
    "use_stdin",
    "use_stdout",
    "use_terminal_size",
    "use_stderr",
    "use_focus",
    "use_focus_manager",
    "use_overlay",
    "use_theme",
    # entry points
    "render",
    "render_to_string",
    # screen
    "set_alternate_screen",
    "enable_mouse",
    # theme
    "Theme",
    "DEFAULT",
    "MONO",
    "HIGH_CONTRAST",
    "set_theme",
    "get_theme",
    "current_theme",
    # widgets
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
    "use_toast",
    "use_dialog",
    "use_command_palette",
    # timers
    "set_timeout",
    "clear_timeout",
    "set_interval",
    "clear_interval",
    "__version__",
]
