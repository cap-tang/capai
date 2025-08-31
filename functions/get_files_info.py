import os
from google.genai import types
from functions.run_python import schema_run_python_file
from functions.get_file_content import schema_get_file_content
from functions.write_file_content import schema_write_file
schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files and directories in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)
available_functions = types.Tool(
        function_declarations=[
            schema_get_files_info, schema_get_file_content, schema_run_python_file, schema_write_file
        ]
    )

def get_files_info(working_directory, directory="."):



    abs_working_directory = os.path.abspath(working_directory)
    full_path_to_check = os.path.join(working_directory, directory)
    abs_full_path_to_check = os.path.abspath(full_path_to_check)

    if not abs_full_path_to_check.startswith(abs_working_directory):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(full_path_to_check):
        return f'Error: "{directory}" is not a directory'

 
    try:
        entries = os.listdir(full_path_to_check)
    except Exception as e:
        return f'Error: Could not list directory "{directory}": {e}'
    result_lines = []
    for entry in entries:
        entry_full_path = os.path.join(full_path_to_check, entry)
        is_dir_value = os.path.isdir(entry_full_path)
        try:
            file_size = os.path.getsize(entry_full_path)
        except Exception as e:
             return f'Error: Could not get size of "{entry}": {e}'
        formatted_line = f'- {entry}: file_size={file_size} bytes, is_dir={is_dir_value}'
        result_lines.append(formatted_line)

    return '\n'.join(result_lines)