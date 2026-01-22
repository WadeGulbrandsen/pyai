import os
import argparse
import sys
from config import MAX_ITERATIONS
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
model_name = 'gemini-2.5-flash'

def run_ai(messages: list[types.Content], verbose=False):
    response = client.models.generate_content(
        model=model_name,
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
            temperature=0),
    )
    
    if response.usage_metadata is None:
        raise RuntimeError(f"No response from GenAI service for {model_name}")
    
    if response.candidates:
        for candidate in response.candidates:
            if candidate.content:
                messages.append(candidate.content)
    
    if verbose:
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {response.usage_metadata.candidates_token_count}")
    
    return response


def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    user_prompt = args.user_prompt
    messages = [types.Content(role="user", parts=[types.Part(text=user_prompt)])]
    
    if args.verbose:
        print(f"User prompt: {user_prompt}")

    final_result = None

    for _ in range(MAX_ITERATIONS):
        response = run_ai(messages, args.verbose)
        
        if response.function_calls:
            function_responses = []
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, verbose=args.verbose)
                if not function_call_result.parts:
                    raise Exception("Error: function_call_result.parts is empty")
                if function_call_result.parts[0].function_response is None:
                    raise Exception("Error: function_call_result.parts[0].function_response is None")
                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("Error: function_call_result.parts[0].function_response.response is None")
                function_responses.append(function_call_result.parts[0])
                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
            messages.append(types.Content(role="user", parts=function_responses))
        else:
            final_result = response.text
            break
    
    if not final_result:
        print(f'Error: Could not get a response after {MAX_ITERATIONS} iterations.')
        sys.exit(1)
    else:
        print(f'Final response:\n{final_result}')


if __name__ == "__main__":
    main()
