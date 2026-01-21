import os
import subprocess

def run_python_file(working_directory, file_path, args=None):
    try:
        working_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_abs, file_path))
        valid_file_path = os.path.commonpath([working_abs, target_file]) == working_abs
        if not valid_file_path:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        os.makedirs(os.path.dirname(target_file), exist_ok=True)

        command = ["python", target_file]
        if args:
            command.extend(args)
        result = subprocess.run(command, capture_output=True, cwd=working_abs, text=True, timeout=30)
        lines = []
        if result.returncode != 0:
            lines.append(f"Process exited with code {result.returncode}")
        if not result.stderr and not result.stdout:
            lines.append("No output produced")
        if result.stdout:
            lines.append(f'STDOUT: {result.stdout}')
        if result.stderr:
            lines.append(f'STDERR: {result.stderr}')
        
        return '\n'.join(lines)
    
    except Exception as e:
        return f"Error: executing Python file: {e}"