import os 
import subprocess
from pathlib import Path 

from google import genai 
from google.genai import types 

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs the specified with the given arguments. Runs with no arguments by default.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the python file.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="The arguments to the function",
            ),
        },
    ),
)

def run_python_file(working_dir, file_path, args = []):
    abs_path = os.path.join(working_dir, file_path)

    is_valid_path = Path(abs_path).resolve().is_relative_to(Path(working_dir).resolve())
    if (not is_valid_path):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

    is_valid_file = os.path.isfile(abs_path)
    if (not is_valid_file):
        return f'Error: File "{file_path}" not found.'

    if (not abs_path.endswith(".py")):
        return f'Error: "{file_path}" is not a Python file.'
    
    python_run_cmd = ["python3", abs_path] + args
    try:
        res = subprocess.run(python_run_cmd, 
                             capture_output = True,
                             text = True,
                             check = True,
                             timeout = 20
              )
    except subprocess.CalledProcessError as e:
        return f"Error: executing Python file: {e}"

    if (len(res.stdout) == 0 and len(res.stderr) == 0):
        return "No output produced"
    if (res.returncode != 0):
        return f"Process exited with code {res.returncode}"
    
    return f"STDOUT: {res.stdout}\nSTDERR: {res.stderr}"
