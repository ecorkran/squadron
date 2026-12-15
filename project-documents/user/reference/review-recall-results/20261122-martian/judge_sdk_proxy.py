"""Answer the harness's chat requests with a Claude model through the Agent SDK: judge_sdk_proxy.py PORT MODEL

A local OpenAI-style /chat/completions endpoint, so the harness's extract, dedup and judge steps (MARTIAN_BASE_URL) run on a
Claude subscription instead of OpenRouter credits. Each request is one tool-less turn: the system messages become the system
prompt and the rest the prompt; nothing else reaches the model. Run it with squadron's python (it imports claude_agent_sdk).
Written for slice 954 (D9), when the OpenRouter balance could no longer pay for the judge.
"""
import asyncio, json, sys, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from claude_agent_sdk import AssistantMessage, ClaudeAgentOptions, ClaudeSDKError, ResultMessage, TextBlock, query
MODEL = sys.argv[2]

async def ask(system, prompt):
    options = ClaudeAgentOptions(model=MODEL, system_prompt=system, tools=[], setting_sources=[], max_turns=1)
    text, error = [], None
    async for message in query(prompt=prompt, options=options):
        if isinstance(message, AssistantMessage):
            text += [block.text for block in message.content if isinstance(block, TextBlock)]
        elif isinstance(message, ResultMessage) and message.is_error:
            error = message.result
    if error or not text:
        raise RuntimeError(error or "no text in the reply")
    return "".join(text)

class Chat(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        system = "\n\n".join(m["content"] for m in body["messages"] if m["role"] == "system")
        prompt = "\n\n".join(m["content"] for m in body["messages"] if m["role"] != "system")
        try:
            reply = {"id": "sdk-proxy", "object": "chat.completion", "created": int(time.time()), "model": MODEL,
                     "choices": [{"index": 0, "message": {"role": "assistant", "content": asyncio.run(ask(system, prompt))}, "finish_reason": "stop"}],
                     "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}}
            status = 200
        except (RuntimeError, OSError, ClaudeSDKError) as err:  # reported to the harness as an API error, which it retries or records
            reply, status = {"error": {"message": str(err), "code": 500}}, 500
        payload = json.dumps(reply).encode()
        self.send_response(status); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(payload))); self.end_headers(); self.wfile.write(payload)
    def log_message(self, *args):
        pass

ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Chat).serve_forever()
