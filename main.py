import argparse
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function


load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)

def main():
    parser = argparse.ArgumentParser(description="AIAgent Prompt")
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose output"
    )
    parser.add_argument(
        "user_prompt",
        type=str,
        help="User Prompt"
    )
    args = parser.parse_args()
    messages = [
        types.Content(
            role="user",
            parts=[types.Part(text=args.user_prompt)]
        )
    ]
    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt
            )
        )
        if len(response.candidates) != 0:
            for candidate in response.candidates:
                messages.append(candidate.content)
        if response.usage_metadata:
            if args.verbose:
                print(f"User prompt: {args.user_prompt}")
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
            if response.function_calls:
                result = []
                for function_call in response.function_calls:
                    function_call_result = call_function(function_call)
                    if len(function_call_result.parts) == 0:
                        raise Exception("Error: function call is empty")
                    elif function_call_result.parts[0].function_response.response is None:
                        raise Exception("Error: function call response is none")
                    else:
                        result.append(function_call_result.parts[0])

                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            else:
                print(response.text)
                break
            messages.append(types.Content(role="user", parts=result))
        else:
            raise RuntimeError("genai client failed to generate content")
        if _ == 19:
            print("Model did not produce a final response")
            sys.exit(1)


if __name__ == "__main__":
    main()
