import os 
import sys
from dotenv import load_dotenv

from google import genai
from google.genai import types

from functions.get_files_info import schema_get_files_info, get_files_info
from functions.get_file_content import schema_get_file_content, get_file_content
from functions.write_file import schema_write_file, write_file
from functions.run_python_file import schema_run_python_file, run_python_file 

def call_function(fn_call_part, verbose = False):
    funcs_dict = {
            "get_files_info"   : get_files_info,
            "get_file_content" : get_file_content,
            "write_file"       : write_file,
            "run_python_file"  : run_python_file,
    }

    if (verbose):
        print(f"Calling function: {fn_call_part.name}({fn_call_part.args})")
    else:
        print(f"Calling function: {fn_call_part}")
    
    if (fn_call_part.name not in funcs_dict):
        return types.Content(
            role = "tool",
            parts = [
                types.Part.from_function_response(
                    name     = fn_call_part.name,
                    response = {"error" : f"Unknown function: {fn_call_part.name}"}
                )
            ],
        )

    res = funcs_dict[fn_call_part.name](working_dir = "./calculator", **fn_call_part.args)
    return types.Content(
        role = "tool",
        parts = [
            types.Part.from_function_response(
                name     = fn_call_part.name,
                response = {"result" : res}
            )
        ]
    )


def main():
    if (len(sys.argv) < 2):
        print("Usage: uv run main.py <prompt> [--verbose]")
        exit(1)
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    user_prompt = sys.argv[1]

    isVerbose = False
    if (len(sys.argv) == 3 and sys.argv[2] == "--verbose"):
        isVerbose = True  

    messages = [
            types.Content(role = "user", parts=[types.Part(text=user_prompt)]),
    ]

    available_functions = types.Tool(
            function_declarations = [
                schema_get_files_info,
                schema_get_file_content,
                schema_write_file,
                schema_run_python_file,
            ]
    )

    system_prompt = """
        You are a helpful AI coding agent.

        When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

        - List files and directories - Usually the first thing to do to see what files / directories exist 
        - Read file contents - Once a candidate file is found, analyze the file content 
        - Execute Python files with optional arguments - Execute the plan once the correct file is analyzed 
        - Write or overwrite files - 

        All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.

        Do the task mentioned using the tools and dont generate any text response until you are done with the task.
        """
    client = genai.Client(api_key = api_key)

    max_iterations = 20
    num_iter = 1

    while (num_iter <= max_iterations):

        num_iter += 1
        response = client.models.generate_content(
                model    = "gemini-2.0-flash-001", 
                contents = messages,
                config   = types.GenerateContentConfig(
                    tools = [available_functions],
                    system_instruction = system_prompt)
                )

        num_prompt_tokens = response.usage_metadata.prompt_token_count
        num_response_tokens = response.usage_metadata.candidates_token_count
        if (isVerbose):
            print("User prompt: {user_prompt}")
            print(f"Prompt tokens: {num_prompt_tokens}")
            print(f"Response tokens: {num_response_tokens}")

        print(f"LLM response:\n {response.text}")
        if (response.text and (not response.function_calls)):
            break

        for candidate in response.candidates:
            messages.append(candidate.content)

        for fn_call in response.function_calls:
            fn_call_res = call_function(fn_call, isVerbose)
            try:
                response_output = fn_call_res.parts[0].function_response.response
                fn_call_res.role = "user"
                messages.append(fn_call_res)

            except Exception as e:
                raise TypeError("Error: output is not formatted correctly\n{e}")

            if (isVerbose):
                print(f"-> {response_output}")


if __name__ == "__main__":
    main()
