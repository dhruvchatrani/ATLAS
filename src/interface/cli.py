from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, RichLog, Input, Static, Label, Button
from textual.containers import Container, Horizontal, Vertical, Grid
from textual.screen import ModalScreen
from textual.reactive import reactive
from langchain_core.messages import HumanMessage, AIMessage

class ThinkingIndicator(Static):
    """A simple 'Thinking...' indicator."""
    def on_mount(self) -> None:
        self.update("Thinking...")
        self.display = False

class CommandConfirmation(ModalScreen[bool]):
    """A modal to confirm risky shell commands."""
    
    def __init__(self, command: str):
        super().__init__()
        self.command = command

    def compose(self) -> ComposeResult:
        yield Grid(
            Label(f"[bold red]SECURITY ALERT[/bold red]\n\nThe agent wants to execute a risky command:\n[yellow]{self.command}[/yellow]\n\nDo you want to proceed?", id="question"),
            Button("Yes (Proceed)", variant="error", id="yes"),
            Button("No (Block)", variant="primary", id="no"),
            id="dialog",
        )

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "yes":
            self.dismiss(True)
        else:
            self.dismiss(False)

class PlanWidget(Static):
    """A widget to display the agent's current plan."""
    plan_text = reactive("No active plan.")

    def render(self) -> str:
        return f"[bold yellow]Current Plan:[/bold yellow]\n{self.plan_text}"

class AtlasTUI(App):
    """Enhanced ATLAS TUI Application."""
    
    CSS = """
        height: 1fr;
    }
        width: 70%;
        height: 1fr;
        border: solid green;
    }
        width: 30%;
        height: 1fr;
        border: solid blue;
        padding: 1;
    }
    RichLog {
        height: 1fr;
    }
    Input {
        dock: bottom;
    }
    ThinkingIndicator {
        color: cyan;
        padding: 1;
    }
        grid-size: 2;
        grid-gutter: 1 2;
        grid-rows: 1fr 3;
        padding: 0 1;
        width: 60;
        height: 15;
        border: thick $background 80%;
        background: $surface;
    }
        column-span: 2;
        height: 1fr;
        width: 1fr;
        content-align: center middle;
    }
    Button {
        width: 1fr;
    }
    """
    
    BINDINGS = [
        ("q", "quit", "Quit"),
        ("c", "clear", "Clear"),
    ]

    def __init__(self, agent_callback=None):
        super().__init__()
        self.agent_callback = agent_callback

    def compose(self) -> ComposeResult:
        yield Header()
        with Container(id="main_container"):
            with Horizontal():
                with Vertical(id="chat_container"):
                    yield RichLog(id="chat_log", highlight=True, markup=True)
                    yield ThinkingIndicator(id="thinking_indicator")
                    yield Input(placeholder="Ask ATLAS anything...", id="user_input")
                with Vertical(id="sidebar"):
                    yield PlanWidget(id="plan_widget")
        yield Footer()

    def on_mount(self) -> None:
        self.log_widget = self.query_one("#chat_log")
        self.log_widget.write("Welcome to [bold green]A.T.L.A.S.[/bold green] (Level 3 Autonomous Agent)")
        self.log_widget.write("System: Tools ready. Memory persistent.")

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        user_input = event.value.strip()
        if user_input:
            self.log_widget.write(f"[bold blue]User:[/bold blue] {user_input}")
            self.query_one("#user_input").value = ""
            await self.process_agent_request(user_input)

    async def process_agent_request(self, user_input: str):
        """Separate method to handle agent logic with thinking indicator."""
        thinking = self.query_one("#thinking_indicator")
        thinking.display = True
        
        if self.agent_callback:
            try:
                response = await self.agent_callback(user_input)
                self.log_widget.write(f"[bold green]ATLAS:[/bold green] {response}")
            except Exception as e:
                self.log_widget.write(f"[bold red]Error:[/bold red] {str(e)}")
        else:
            self.log_widget.write("[bold yellow]System:[/bold yellow] Agent logic not connected.")
        
        thinking.display = False

    async def confirm_command(self, command: str) -> bool:
        """Triggers the confirmation modal."""
        return await self.push_screen_wait(CommandConfirmation(command))

    async def write_to_log(self, text: str):
        """Allows background tasks to write to the chat log."""
        self.query_one("#chat_log").write(text)

    def update_plan(self, plan: str):
        """Updates the plan sidebar."""
        self.query_one("#plan_widget").plan_text = plan
