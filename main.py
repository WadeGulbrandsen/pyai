import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from functions.call_function import available_functions, call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("Could not get API key from GEMINI_API_KEY")


client = genai.Client(api_key=api_key)
model = 'gemini-2.5-flash'

def run_ai(messages: list[types.Content], verbose=False):
    response = client.models.generate_content(
        model=model,
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
            temperature=0),
    )
    
    if response.usage_metadata is None:
        raise RuntimeError(f"No response from GenAI service for {model}")
    
    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
    
    if response.function_calls:
        function_results = []
        for function_call in response.function_calls:
            function_call_result = call_function(function_call, verbose=verbose)
            if not function_call_result.parts:
                raise Exception("Error: function_call_result.parts is empty")
            if function_call_result.parts[0].function_response is None:
                raise Exception("Error: function_call_result.parts[0].function_response is None")
            if function_call_result.parts[0].function_response.response is None:
                raise Exception("Error: function_call_result.parts[0].function_response.response is None")
            function_results.append(function_call_result.parts[0].function_response.response)
            if verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")

def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    user_prompt = args.user_prompt
    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]
    
    if args.verbose:
        print(f"User prompt: {user_prompt}")

    run_ai(messages, args.verbose)


if __name__ == "__main__":
    main()
