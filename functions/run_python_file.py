import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute the Python file with optional arguments specified by file_path relative to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the file, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Additional arguments to be passed into the Python script (Default is none)",
                items=types.Schema(
                    type=types.Type.STRING,
                    description="Argument to be passed into the Python script"
                ),
            ),
        },
    ),
)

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