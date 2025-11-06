import os 
from pathlib import Path

from google import genai 
from google.genai import types 

from . import config 

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Lists the content of the file upto 10000 characters. The requested file should be in the working directory hierarchy.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file. The path is relative to the working directory. Trying to access files outside the working directory results in an error",
            ),
        },
    ),
)

def get_file_content(working_dir, file_path):
    abs_path = os.path.join(working_dir, file_path)

    is_valid_path = Path(abs_path).resolve().is_relative_to(Path(working_dir).resolve())
    if (not is_valid_path):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    
    is_valid_file = os.path.isfile(abs_path)
    if (not is_valid_file):
        return f'Error: File not found or is not a regular file: "{file_path}"'

    try:
        with open(abs_path, "r") as f:
            file_contents = f.read()
    except Exception as e:
        return f"Error: Unable to open/read file {file_path}\n{e}"
    
    TRUNCATE_MSG = f'[...File "{file_path}" truncated at {config.FILE_LIMIT} characters]'
    if (len(file_contents) > config.FILE_LIMIT):
        file_contents = file_contents[:config.FILE_LIMIT]
        file_contents += TRUNCATE_MSG
    
    return file_contents


