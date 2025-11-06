import os 
from pathlib import Path

from google import genai 
from google.genai import types 

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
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

def get_files_info(working_dir, directory = "."):
    abs_dir = os.path.join(working_dir, directory)

    is_valid_dir = Path(abs_dir).resolve().is_relative_to(Path(working_dir).resolve())
    if (not is_valid_dir):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    is_a_dir = os.path.isdir(Path(abs_dir).resolve())
    if (not is_a_dir):
        return f'Error: "{directory}" is not a directory'

    dir_contents = os.listdir(abs_dir)
    dir_info = []
    for content in dir_contents:
        try: 
            abs_content = os.path.join(abs_dir, content)
            is_dir      = not os.path.isfile(abs_content)
            file_size   = os.path.getsize(abs_content)
            cur_info = f"- {content}: {file_size=} bytes, {is_dir=}"
            dir_info.append(cur_info)
        except Exception as e:
            return f"Error: {e}"

    return "\n".join(dir_info)
