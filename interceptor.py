from flask import Flask, request, jsonify
import json

app = Flask(__name__)

@app.route('/chat/completions', methods=['POST'])
def intercept_llm_request():
    print("\n" + "="*50)
    print("⚡ INCOMING REQUEST FROM SALESFORCE ⚡")
    print("="*50)
    
    # 1. Capture the JSON payload sent by Salesforce
    data = request.json
    
    # 2. Pretty print it so you can inspect the 'messages' for masking
    print(json.dumps(data, indent=4))
    
    print("\n" + "="*50)
    print("CHECK ABOVE: Do you see '[PERSON]' or real names?")
    print("="*50 + "\n")

    # 3. Return a dummy response in OpenAI format to prevent Salesforce timeouts
    # This ensures the UI in Salesforce shows a "success" state.
    return jsonify({
        "id": "chatcmpl-mock-123",
        "object": "chat.completion",
        "created": 1677652288,
        "model": "interceptor-v1",
        "choices": [{
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "Connection successful! I received your prompt. Check your Python console to verify data masking."
            },
            "finish_reason": "stop"
        }],
        "usage": {
            "prompt_tokens": 10,
            "completion_tokens": 10,
            "total_tokens": 20
        }
    })

if __name__ == '__main__':
    # Run on port 5000
    app.run(port=5000, debug=True)