import os
from google.genai import types
from functions.get_file_content import get_file_content
from functions.get_files_info import get_files_info
from functions.write_file_content import write_file
from functions.run_python import run_python_file

def call_function(function_call_part, verbose=False):
    function_name = function_call_part.name
    kwargs = dict(function_call_part.args or {})
    kwargs["working_directory"] = "./calculator"
    functions = {
    "get_file_content": get_file_content,
    "get_files_info": get_files_info,
    "write_file_content": write_file,   
    "write_file": write_file,   
    "run_python": run_python_file,      
    "run_python_file": run_python_file, 
}

    fn = functions.get(function_name)
    if fn is None:
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_name,
                    response={"error": f"Unknown function: {function_name}"},
                )
            ],
        )

    if verbose:
        print(f"Calling function: {function_name}({kwargs})")

    function_result = fn(**kwargs)

    
    

    return types.Content(
        role="tool",
        parts=[
            types.Part.from_function_response(
                name=function_name,
                response={"result": function_result},
            )
        ],
    )
