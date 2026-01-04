import os
from pathlib import Path
from google.genai import types


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, directory))
    # Will be True or False
    valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
    if directory == ".":
        directory = "current"
    tmp = [f"Result for '{directory}' directory:"]
    if not valid_target_dir:
        tmp.append(f'Error: Cannot list "{directory}" as it is outside the permitted working directory')
        return "\n".join(tmp)
    try:
        path = Path(target_dir)
        for item in path.iterdir():
            tmp.append(f" - {item.name}: file_size={item.stat().st_size} bytes, is_dir={item.is_dir()}")
    except Exception:
        tmp.append("Error: Cannot list files info")
    return "\n".join(tmp)
