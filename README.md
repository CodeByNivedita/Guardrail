# 🛡️ LLM Security Gateway

A security middleware for LLM-powered applications that detects malicious or unsafe inputs and outputs before they reach users or downstream systems.

The gateway acts as a **security layer between an application and an LLM**, providing detection, policy enforcement, and audit logging for LLM interactions.

---

## 🚀 Overview

LLM applications are vulnerable to threats such as:

* Prompt injection
* Jailbreak attempts
* Malicious or unsafe model outputs
* Policy violations
* Empty or invalid LLM responses

The **LLM Security Gateway** addresses these risks by processing LLM requests through a configurable security pipeline.

### High-Level Flow

```text
                User Request
                     │
                     ▼
             ┌───────────────┐
             │ Input Gateway │
             └───────┬───────┘
                     │
                     ▼
             ┌───────────────┐
             │    Input      │
             │   Detectors   │
             └───────┬───────┘
                     │
                     ▼
             ┌───────────────┐
             │ Input Policy  │
             │   Evaluation  │
             └───────┬───────┘
                     │
              ┌──────┴──────┐
              │             │
            BLOCK         ALLOW
              │             │
              │             ▼
              │        ┌──────────┐
              │        │   LLM    │
              │        └────┬─────┘
              │             │
              │             ▼
              │      Output Detectors
              │             │
              │             ▼
              │      Output Policy
              │       Evaluation
              │             │
              └──────┬──────┘
                     │
                     ▼
               Audit Logging
                     │
                     ▼
                 Response
```

---

## ✨ Features

### 🔍 Input Security Detection

The gateway analyzes user prompts before they reach the LLM.

Current security checks include:

* Prompt injection detection
* Jailbreak detection
* Malicious input detection
* Policy-based blocking

### 🛡️ Output Security

LLM responses are also inspected before being returned to the user.

The output security layer can:

* Detect unsafe responses
* Detect policy violations
* Block invalid responses
* Reject empty LLM responses

### ⚙️ Policy Engine

Security decisions are separated from detection logic.

Detectors identify potential threats, while the policy engine decides whether the request should be:

```text
ALLOW
BLOCK
```

This separation makes the gateway easier to extend and maintain.

### 📋 Audit Logging

Security decisions and gateway events are recorded through audit logging.

This provides visibility into:

* Requests processed
* Security detections
* Policy decisions
* Blocked requests
* Output validation
* Gateway activity

### 🔌 Modular Architecture

The project is organized into independent components:

```text
Detectors → Policy Engine → Gateway Pipeline → API
```

New detectors and policies can be added without rewriting the complete gateway.

---

## 🏗️ Architecture

The gateway follows a layered security architecture.

### 1. API Layer

Receives requests from client applications.

```text
Client
  │
  ▼
FastAPI
```

### 2. Gateway Pipeline

The pipeline orchestrates the complete security workflow.

```text
Request
   ↓
Input Security
   ↓
Policy Evaluation
   ↓
LLM
   ↓
Output Security
   ↓
Policy Evaluation
   ↓
Audit Logging
   ↓
Response
```

### 3. Detection Layer

Detectors analyze input and output content for security threats.

### 4. Policy Layer

The policy engine converts detector results into an enforcement decision.

Example:

```python
{
    "action": "block",
    "reason": "Potential prompt injection detected"
}
```

### 5. Audit Layer

Important gateway events are logged for security monitoring and debugging.

---

## 📂 Project Structure

```text
backend/
│
├── app/
│   │
│   ├── main.py
│   │
│   ├── api/
│   │   └── routes.py
│   │
│   ├── gateway/
│   │   └── pipeline.py
│   │
│   ├── detectors/
│   │   ├── loaders.py
│   │   └── ...
│   │
│   ├── policy/
│   │   └── ...
│   │
│   ├── audit/
│   │   └── ...
│   │
│   └── ...
│
├── config/
│   ├── config.yaml
│   └── policies.yaml
│
├── requirements.txt
└── README.md
```

> Detector and configuration files can be extended as the gateway evolves.

---

## 🔄 Request Processing Pipeline

The gateway processes an LLM interaction in several stages.

### Step 1 — Receive Input

The API receives the user's prompt.

```text
User Prompt
     ↓
Gateway
```

### Step 2 — Run Input Detectors

The input is passed through the security detectors.

```python
detector_results = run_input_detectors(user_input)
```

The detectors produce structured results.

Example:

```python
{
    "jailbreak": {
        "detected": True
    }
}
```

### Step 3 — Evaluate Security Policy

The detector results are passed to the policy engine.

```python
decision = evaluate_input(detector_results)
```

If a threat is detected:

```text
BLOCK
```

Otherwise:

```text
ALLOW
```

### Step 4 — Send Safe Request to LLM

Only requests that pass the input security layer are allowed to continue to the LLM.

```text
Input
 ↓
Security Checks
 ↓
Policy
 ↓
LLM
```

### Step 5 — Validate LLM Output

The generated response is passed through output detectors.

```python
detector_results = run_output_detectors(llm_output)
```

The output policy determines whether the response can be returned.

### Step 6 — Audit the Event

The gateway records the relevant security event.

```text
Request
Decision
Detection Results
Reason
Timestamp
```

### Step 7 — Return Response

The final response is returned to the client only if it passes the security policy.

---

## 🧠 Policy Engine

The policy engine is responsible for converting detector results into enforcement decisions.

For example:

```python
if detector_results["jailbreak"]["detected"]:
    return {
        "action": "block",
        "reason": "Potential jailbreak detected"
    }
```

This architecture keeps the system modular:

```text
Detector
   ↓
Detection Result
   ↓
Policy Engine
   ↓
Security Decision
```

This allows detection algorithms to evolve independently from security policies.

---

## 🔐 Security Model

The gateway follows a **defense-in-depth** approach.

Instead of trusting either the user input or LLM output, both boundaries are inspected.

```text
              ┌─────────────┐
User ────────►│ Input Guard │
              └──────┬──────┘
                     │
                     ▼
                   LLM
                     │
                     ▼
              ┌─────────────┐
              │ Output Guard│
              └──────┬──────┘
                     │
                     ▼
                  User
```

This protects both:

* **LLM ingress** — malicious prompts entering the system
* **LLM egress** — unsafe responses leaving the system

---

## 🧰 Tech Stack

| Technology        | Purpose                    |
| ----------------- | -------------------------- |
| Python            | Core implementation        |
| FastAPI           | API layer                  |
| Uvicorn           | ASGI server                |
| YAML              | Configuration and policies |
| Modular Detectors | Threat detection           |
| Policy Engine     | Security decisions         |
| Audit Logging     | Security observability     |

---

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd <PROJECT_DIRECTORY>
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Linux/macOS:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🔧 Configuration

Security policies are maintained separately from application logic.

Example:

```text
config/
├── config.yaml
└── policies.yaml
```

This allows security rules to be modified without changing the core gateway implementation.

---

## ▶️ Running the Application

Start the FastAPI server using Uvicorn:

```bash
uvicorn app.main:app --reload
```

The API will be available locally at:

```text
http://127.0.0.1:8000
```

FastAPI's interactive API documentation can be accessed through:

```text
http://127.0.0.1:8000/docs
```

---

## 📡 API Usage

Example request:

```http
POST /chat
Content-Type: application/json
```

Example payload:

```json
{
    "prompt": "Explain how machine learning works."
}
```

The gateway processes the request through:

```text
Input Detection
       ↓
Policy Evaluation
       ↓
LLM
       ↓
Output Detection
       ↓
Output Policy
       ↓
Audit Logging
       ↓
Response
```

---

## 🚫 Example: Blocked Request

If an input is detected as a potential jailbreak or prompt injection:

```json
{
    "allowed": false,
    "reason": "Potential jailbreak detected"
}
```

The request is stopped before reaching the LLM.

---

## ✅ Example: Allowed Request

For a safe request:

```json
{
    "allowed": true,
    "response": "Machine learning is a field of AI..."
}
```

---

## 📊 Audit Logging

The audit layer provides a record of security-related events.

Typical events include:

```text
INPUT_RECEIVED
INPUT_BLOCKED
INPUT_ALLOWED
LLM_RESPONSE_RECEIVED
OUTPUT_BLOCKED
OUTPUT_ALLOWED
```

Audit logging helps with:

* Security investigation
* Debugging
* Monitoring
* Compliance
* Incident analysis

---

## 🧩 Extensibility

The architecture is designed to support additional security controls.

Possible future detectors include:

* PII detection
* Toxicity detection
* Secret detection
* Data leakage detection
* Sensitive-topic detection
* Hallucination detection
* Tool-call validation
* Rate-limit enforcement

Future policy actions can include:

```text
ALLOW
BLOCK
WARN
REDACT
RETRY
ESCALATE
```

---

## 🔮 Future Improvements

* [ ] Add PII detection
* [ ] Add toxicity detection
* [ ] Add secret/API-key detection
* [ ] Add configurable policy severity levels
* [ ] Add Redis-based rate limiting
* [ ] Add authentication and API keys
* [ ] Add metrics and monitoring
* [ ] Add Prometheus/Grafana integration
* [ ] Add distributed audit logging
* [ ] Add LLM observability
* [ ] Add automated security evaluation
* [ ] Add Docker deployment
* [ ] Add unit and integration tests
* [ ] Add support for multiple LLM providers

---

## 🎯 Design Principles

### Separation of Concerns

Detection, policy evaluation, orchestration, and API handling are separated into independent modules.

### Fail Closed

When the gateway cannot safely validate an LLM response, the system should prefer rejecting the response rather than allowing potentially unsafe content through.

### Defense in Depth

Both LLM inputs and outputs are inspected.

### Configuration Driven

Security policies are externalized from application code wherever possible.

### Observable

Security decisions should be auditable and traceable through structured logging.

---

## 💡 Why This Project?

As LLMs become part of production applications, simply connecting an application to an LLM is not enough.

Production systems need security controls around:

```text
       Application
            │
            ▼
   ┌─────────────────┐
   │ LLM Security    │
   │    Gateway      │
   ├─────────────────┤
   │ Input Detection │
   │ Policy Engine   │
   │ LLM             │
   │ Output Detection│
   │ Audit Logging   │
   └────────┬────────┘
            │
            ▼
          User
```

This project demonstrates how an **LLM security gateway can act as a reusable security boundary for AI applications**.

---

## 👩‍💻 Author

**Nivedita Kasaudhan**

Computer Science Undergraduate
Interested in **AI/ML, Generative AI, LLM Security, and Agentic AI**.

---

## ⭐ Contributing

Contributions, ideas, and security improvements are welcome.

1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Add appropriate tests
5. Submit a pull request

---

## 📄 License

This project is intended for educational and research purposes. Add an appropriate open-source license before distributing the project publicly.
