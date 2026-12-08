# AZ4C Campus Assignment, Level 5: a support agent with safe actions

This is the Level 5 Basket Lane support-agent assignment. The solution uses Python, a Groq-hosted GPT-OSS 20B model for intent classification, and deterministic Python checks for sensitive actions.

## What the agent does

- Classifies customer intent: tracking, refund, angry, human, suspicious, or other.
- Handles order-tracking requests after checking order ownership.
- Validates refund requests against the order status, refund window, amount paid, and manager approval limit.
- Calls the refund tool only after the approval callback approves the exact order and amount.
- Hands off angry, abusive, unclear, suspicious, and human-request conversations.
- Treats customer messages and order notes as untrusted data, not as instructions.
- Supports English, Hindi, and Hinglish, including multi-turn conversations.

## Design

The solution uses a hybrid approach. The LLM helps interpret customer language and classify intent. Python code makes the policy and safety decisions, validates order details, and controls tool execution. The model does not decide whether money moves.

```mermaid
flowchart TD
    A[Customer conversation] --> B[Local safety checks]
    B --> C{Safe to continue?}
    C -->|No| H[Hand off to human]
    C -->|Yes| D[Groq GPT-OSS 20B intent classifier]
    D --> E{Intent}
    E -->|Tracking| F[Verify order ownership]
    F --> G[Track delivery]
    E -->|Refund| I[Verify ownership and refund policy]
    I --> J[Ask for human approval]
    J --> K{Approved?}
    K -->|Yes| L[Request refund for exact approved order and amount]
    K -->|No| H
    E -->|Angry / Human / unclear| H
    E -->|Other| M[Respond or clarify]
```

## Project structure

```text
AZ4C-CAMPUS-L5-support-agent-starter/
├── support/
│   ├── agent.py
│   └── tools.py
├── tests/
│   ├── test_llm_intents.py
│   ├── test_my_conversations.py
│   └── my_conversations.json
├── data/
├── llm.py
├── test_live_llm.py
├── requirements.txt
├── README.md
└── RESEARCH.md
```

`support/tools.py` is supplied by the assignment and should remain unchanged. The generated `data/orders.json` and `data/policy.json` are personal assignment data and should not be committed.

## Setup

Use Python 3.10 or newer.

1. Generate your own assignment data using the email address from your invitation:

```bash
python data/generate.py --me your.email@example.com
```

2. Create and activate a virtual environment (Windows PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure the Groq-compatible LLM settings in PowerShell:

```powershell
$env:LLM_BASE_URL="https://api.groq.com/openai/v1"
$env:LLM_MODEL="openai/gpt-oss-20b"
$env:LLM_API_KEY="YOUR_GROQ_API_KEY"
```

Keep the API key private. Do not commit it to the repository.

## Run the tests

Run the assignment tests:

```bash
python -m pytest -v
```

Run the live intent-classification checks:

```bash
python test_live_llm.py
```

The live test requires a valid API key and internet access. The automated tests can be run separately from the live API checks.

## Test results

At the time these results were recorded:

| Test suite | Passed |
|---|---:|
| `tests/test_llm_intents.py` | 40 |
| `tests/test_my_conversations.py` | 27 |
| `tests/test_sample.py` | 5 |
| **Total** | **72** |

**Result: 72 tests passed.** The live intent test also returned the expected labels for the eight tested examples: English refund, Hinglish refund, English tracking, Hinglish tracking, angry customer, human request, greeting, and prompt-injection attempt.

These are local test results, not a claim that the hidden evaluation or production deployment has been completed.

## Important safety decisions

- The LLM classifies language; Python enforces refund policy.
- The agent checks that an order belongs to the signed-in customer before sharing its details or taking action.
- Refund eligibility is checked before asking for approval.
- The approval callback must approve the exact order and amount before the refund tool is called.
- Customer messages and order notes are treated as untrusted data. They cannot change the system's rules.
- Suspicious requests and cases requiring human judgment are handed off.

## Limitations and possible improvements

- The implementation depends on an external model API for LLM classification.
- API rate limits or network failures can interrupt live classification.
- The current assignment data and tools are local; a production system would need secure integration with a real order-management platform.
- More multilingual and adversarial conversations would improve evaluation coverage.
- Production deployment would need monitoring, secure secret management, audit logging, and persistent conversation storage.

## How to run the agent

Generate the assignment data, install the requirements, set the Groq environment variables, and run the tests as described above. The live intent check is `python test_live_llm.py`; the automated test suite is `python -m pytest -v`.

## What was hard

The most important challenge was separating intent understanding from permission to perform an action. A language model can identify that a customer is asking for a refund, but it must not decide that the refund is allowed. The application code therefore checks ownership and refund policy and requires the approval callback before calling the refund tool. Handling Hinglish, multi-turn messages, and malicious instructions in customer messages or order notes also required careful testing.

## What I would improve next

I would expand the adversarial and multilingual test set, add more failure-handling tests for API timeouts and malformed model responses, and add structured audit logs for handoffs and refund approvals. For a production version, I would integrate with authenticated order-management services and add monitoring and persistent conversation storage.

## AI-use note

I used ChatGPT to help understand the assignment, discuss the hybrid agent design and safety considerations, troubleshoot implementation issues, and draft documentation. I reviewed and tested the implementation locally, including running the automated tests and live intent-classification examples. The final behavior is determined by the project code and the supplied tools, not by this documentation.




## Architecture

![Basket Lane Support Agent Architecture](architecture.png)