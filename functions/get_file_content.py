import os
from config import MAX_CHARS
from google.genai import types

schema_get_files_content = types.FunctionDeclaration(
    name="get_file_content",
    description=f"Read file contents specified by file_path relative to the working directory. If the contents of the fire are longer than {MAX_CHARS} they will be truncated.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        required=["file_path"],
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to the file, relative to the working directory",
            ),
        },
    ),
)

def get_file_content(working_directory, file_path):
    try:
        working_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_abs, file_path))
        valid_file_path = os.path.commonpath([working_abs, target_file]) == working_abs
        if not valid_file_path:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        with open(target_file) as f:
            content = f.read(MAX_CHARS)
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'
        
        return content
    except Exception as e:
        return f'Error: {e}'