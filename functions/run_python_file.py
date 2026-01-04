import os
import subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a file from a specified directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Directory path used to access the file to run, relative to the working directory (default is the working directory itself)",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                        type=types.Type.STRING,
                        description="arguments to pass to the file",
                    ),
                description="List arguments to pass to the file",
            )
        },
        required=["file_path"],
    ),
)

def run_python_file(working_directory, file_path, args=None):
    working_dir_abs = os.path.abspath(working_directory)
    target_dir = os.path.normpath(os.path.join(working_dir_abs, file_path))
    # Will be True or False
    valid_target_dir = os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
    if not valid_target_dir:
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    elif not os.path.isfile(target_dir):
        return f'Error: "{file_path}" does not exist or is not a regular file'
    elif not target_dir.endswith(".py"):
        return f'Error: "{file_path}" is not a Python file'
    else:
        try:
            res = []
            command = ["python", file_path]
            if args is not None:
                command.extend(args)
            run_process = subprocess.run(command, cwd=working_dir_abs, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=30)
            if run_process.returncode != 0:
                res.append(f"Process exited with code {run_process.returncode}")
            if not run_process.stdout and not run_process.stderr:
                res.append(f"No output produced")
            else:
                res.append(f"STDOUT: {run_process.stdout}, STDERR: {run_process.stderr}")
            return "\n".join(res)
        except Exception as e:
            return f"Error: executing Python file: {e}"

