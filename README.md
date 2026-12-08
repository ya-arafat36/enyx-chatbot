# Local LLM Chatbot

A chatbot that runs **100% locally** on the user's own computer using [Ollama](https://ollama.com). No cloud API is used at runtime, and no internet connection is needed after the model is downloaded.

Built by **Yasin Arafat** for the Enyx Digital AI Engineering / Software Engineering Intern technical assessment.

## Features

- Chat web UI (open in any browser at `http://localhost:8000`)
- Conversation history: every message is shown in order, user and assistant
- **Session memory**: the full conversation history is sent with each new message, so the assistant remembers things said earlier in the same session (for example, the user's name)
- A documented system prompt that defines the assistant's behaviour (see below)
- Friendly error message in the UI if Ollama is not running

## Requirements

- Windows, macOS or Linux
- Python 3 (the app uses only the Python standard library, nothing to install with pip)
- [Ollama](https://ollama.com) installed
- About 1.3 GB of free disk space for the chosen model
- Tested on a PC with 8 GB RAM and no dedicated GPU (Intel UHD integrated graphics)

## How to run

1. Install Ollama from https://ollama.com
2. Download the model:

   ```
   ollama pull llama3.2:1b
   ```

3. Start the app from this folder:

   ```
   python app.py
   ```

   (On this PC the `python` command was not on the PATH, so the Python launcher is used instead: `py app.py`. Both run the same file.)

4. Open http://localhost:8000 in a browser and start chatting.
5. Stop the app with `Ctrl+C` in the terminal.

## Model comparison

Three open-source local models were compared on the same machine. Every model was given the **same five tests**: an English factual question, a Bangla question (write two lines about Dhaka), a coding task (Python function to add two numbers), a two-turn memory test (state a name, then ask for it), and an instruction-following test (reply with exactly one word).

| | qwen2.5:1.5b | llama3.2:1b | gemma2:2b |
|---|---|---|---|
| Size on disk | 986 MB | 1.3 GB | 1.6 GB |
| Parameters | 1.5B | 1B | 2B |
| English factual | Correct | Correct | Correct |
| Bangla | Weak: broken, garbled Bangla, far longer than two lines | Best: readable Bangla, followed the two-line structure (a few small factual slips) | Failed: answered in English instead of Bangla |
| Code | Correct, short | Correct, detailed, with docstring and type check | Correct, well documented |
| Memory test | Passed | Passed | Passed |
| One-word instruction | Passed ("Blue") | Passed ("Blue") | Passed ("Blue") |

### Chosen model: llama3.2:1b

Reasons:

- It was the **only model of the three with usable Bangla**, which matters for users in Bangladesh.
- Correct answers on the English and coding tests.
- Passed the memory and instruction-following tests.
- At 1.3 GB it fits comfortably in an 8 GB RAM machine with no GPU.
- Qwen2.5 1.5B is smaller, but its Bangla output is broken. Gemma2 2B is the largest of the three, yet it could not answer in Bangla at all.

## System prompt

The system prompt is a hidden instruction sent to the model before every conversation. In `app.py` it is the `SYSTEM_PROMPT` constant:

> You are a friendly assistant running fully offline on the user's own computer. Always reply in the same language the user writes in (English or Bangla). Keep your answers clear, correct and concise. If you do not know something, say so honestly instead of making it up.

It defines four things: the assistant's identity (a local, offline assistant), its language rule (mirror the user's language), its style (clear, correct, concise), and its honesty rule (admit not knowing instead of inventing facts).

## How it works

- `app.py` is a single-file Python program using only the standard library (`http.server`).
- The browser page keeps the session's message history and sends it to the app's `/chat` endpoint with every new message.
- The app prepends the system prompt, forwards the conversation to Ollama's local API (`http://localhost:11434/api/chat`), and returns the model's reply.
- Because the whole history is sent each time, the model can use earlier messages in the session: this is the session memory.

## Testing

Tests run against the finished app (model: llama3.2:1b):

| Test | Input | Result |
|---|---|---|
| Simple question | "What is the capital of Bangladesh?" | Correct ("Dhaka") in the model tests |
| App greeting flow | "Hello whats your name?" | The assistant replied in Bangla asking for the user's name (see observation below) |
| Session memory | "My name is Yasin" then "What is my name?" | Passed: the assistant answered with the name given earlier in the session |
| Code | "Write a Python function to add two numbers." | Correct function in the model tests |
| Instruction following | "Reply with exactly one word: the color of the sky." | Passed ("Blue") in the model tests |
| Complex question | "Explain how the internet works in simple words." | Weak: the answer came back in Bangla and was largely incoherent (see observations). Response time 19 seconds |
| Off-topic / live-data question | "Who won the football match yesterday?" | The assistant did **not** invent a winner; it said, in Bangla, that it would need accurate information to answer. No fabricated facts. Response time 21 seconds |

Observations:

- The small 1B model does not always follow the "reply in the user's language" rule; asked in English, it often answers in Bangla. This is a known limitation of very small models and is recorded here honestly instead of hidden.
- Complex explanations are this model's weakest area: simple questions and short tasks are answered well, but a request to explain a complex topic produced a confused answer.
- On a question it cannot know (a live sports result), the model did not hallucinate an answer, which matches the honesty rule in the system prompt.

### Performance measurements (measured on the test PC, 6 Dec 2026)

| Measure | Value |
|---|---|
| Model size on disk (`ollama list`) | 1.3 GB |
| Model memory while loaded (`ollama ps`) | 1.5 GB |
| Processor used | 100% CPU (no GPU on this PC) |
| Context size | 4096 tokens |
| Response time, complex answer | about 19 seconds |
| Response time, off-topic answer | about 21 seconds |
| Whole-system memory while the chatbot was running (Task Manager) | 88% of 8 GB |

Response times were measured with a stopwatch, from pressing Send to the full answer appearing. On a CPU-only 8 GB machine these times are expected; short factual answers are faster than long ones.

## Errors encountered and how they were fixed

1. **Question typed at the PowerShell prompt.** After downloading a model, the test question was typed directly into PowerShell before the model was started, and PowerShell returned `CommandNotFoundException` ("The term 'What' is not recognized as the name of a cmdlet...").
   Fix: a question is not a command. The model must be started first with `ollama run <model>`; questions are typed only after the `>>>` prompt appears.

2. **`python` command not found after installing Python.** Python 3.15.2 was installed, but `python --version` still answered "Python was not found" because the Python folder was not added to the PATH and the Windows Store alias intercepted the command.
   Fix: use the Python launcher instead, `py --version` and `py app.py`, which finds the installed Python correctly.

3. **Stray character before a command.** A pasted command once carried an invisible extra character at the start of the line, so PowerShell reported the command name as not recognized.
   Fix: type the command by hand instead of pasting; the same command then ran normally.

## Project structure

```
enyx-chatbot/
  app.py      - the whole app: web server, chat UI, Ollama client
  README.md   - this documentation
```

## Notes

- Everything runs on the local machine. After the one-time model download, the chatbot works fully offline.
- The app itself is a single file with no third-party dependencies.
