import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import sys
from functions.get_files_info import available_functions
from functions.call_function import call_function

system_prompt = """
You are a helpful AI coding agent.

When asked anything about the project, first call get_files_info on "." to discover files,
then call get_file_content on likely files. Do not ask the user to clarify before inspecting files.  
Never wait for user input if tools can answer.

Allowed operations:
- List files and directories
- Read file contents
- Execute Python files with optional arguments
- Write or overwrite files

Tool usage:
- To list files/directories: use get_files_info (for root/current, pass directory=".")
- To read a file’s contents: use get_file_content with file_path
- To run a Python file: use run_python_file with file_path (and optional args array)
- To write a file: use write_file with file_path and content
-If args aren’t provided, use args=[] by default.

All paths are relative; do not include the working directory. 

If the user asks to run a Python file without specifying args, call run_python_file with an empty args list (args=[]). Do not ask for clarification.
"""

def generate_content(messages, client, verbose=False):
    response = client.models.generate_content(
        model="gemini-2.0-flash-001",
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
        ),
    )
    for cand in response.candidates:
        messages.append(cand.content)
    return response

def main():
    args = []
    verbose = False
    for arg in sys.argv[1:]:
        if not arg.startswith("--"):
            args.append(arg)
    if "--verbose" in sys.argv:
        verbose = True
    if len(sys.argv) < 2:
        print("Error: No prompt provided.")
        sys.exit(1)

    user_prompt = " ".join(args)

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]
    if verbose:
        print(f"User prompt: {user_prompt}")
    for _ in range(20):
        try:
            response = generate_content(messages, client, verbose=verbose)

            cand = response.candidates[0] if response.candidates else None
            function_calls = []
            if cand:
                for part in cand.content.parts:
                    if getattr(part, "function_call", None):
                        function_calls.append(part.function_call)

            if function_calls:
                for fc in function_calls:
                    print(f"- Calling function: {fc.name}")  # add this line
                    function_call_result = call_function(fc, verbose=verbose)
                    if not function_call_result.parts or not getattr(function_call_result.parts[0], "function_response", None):
                        raise RuntimeError("No function response returned from call_function")
                    messages.append(types.Content(role="user", parts=function_call_result.parts))
                    if verbose:
                        print(f"-> {function_call_result.parts[0].function_response.response}")
                continue

            if response.text:
                print(response.text)
                break

        except Exception as e:
            if verbose:
                print(f"Error: {e}")
            break

if __name__ == "__main__":
    main()