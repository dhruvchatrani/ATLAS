import asyncio
import shlex
from typing import List, Optional

class ShellTool:
    """
    The Executive Spoke: A sandboxed shell interface for safe interaction with the OS.
    """
    
    ALLOWLIST = [
        "ls", "cat", "grep", "head", "tail", "git status", "git log",
        "pwd", "whoami", "date", "uptime", "free", "df"
    ]
    
    DESTRUCTIVE_COMMANDS = ["rm", "mv", "chmod", "chown", "dd", "git reset", "git clean"]

    @staticmethod
    async def execute(command_string: str) -> str:
        """
        Executes a shell command safely.
        
        Args:
            command_string: The raw command string from the agent.
            
        Returns:
            The output of the command or an error message.
        """
        try:
            args = shlex.split(command_string)
            if not args:
                return "Error: Empty command."
            
            base_cmd = args[0]
            
            full_cmd_check = " ".join(args[:2]) if len(args) > 1 else args[0]
            
            is_allowed = False
            for allowed in ShellTool.ALLOWLIST:
                if command_string.startswith(allowed):
                    is_allowed = True
                    break
            
            if not is_allowed:
                if any(cmd in base_cmd for cmd in ShellTool.DESTRUCTIVE_COMMANDS):
                    return f"Error: Command '{base_cmd}' requires human-in-the-loop confirmation (Security Layer 3)."
                return f"Error: Command '{base_cmd}' is not in the allowlist of safe binaries."

            process = await asyncio.create_subprocess_exec(
                *args,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                return stdout.decode().strip()
            else:
                return f"Error ({process.returncode}): {stderr.decode().strip()}"
                
        except Exception as e:
            return f"Exception: {str(e)}"

