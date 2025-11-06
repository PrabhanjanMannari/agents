import os 
from pathlib import Path 

from google import genai 
from google.genai import types 

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Writes content to a file. The file_path should be relative to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file_path to write the file. If the file already exists, it will be overwritten. The file_path should be in the working directory hierarchy",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content to be written to the file",
            ),
        },
    ),
)


def write_file(working_dir, file_path, content):
    abs_path = os.path.join(working_dir, file_path)

    is_valid_path = Path(abs_path).resolve().is_relative_to(Path(working_dir).resolve())
    if (not is_valid_path):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'

    try:
        with open(abs_path, "w") as f:
            f.write(content)

    except Exception as e:
        return f"Unable to open/write to file {file_path}\n{e}"

    return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
