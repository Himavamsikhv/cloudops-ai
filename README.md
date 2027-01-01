# CloudOps AI

Hybrid DevOps and AI incident monitoring platform built by Hima Vamsi.

## Overview

CloudOps AI demonstrates automated build, testing, container deployment, cloud monitoring, and LLM-assisted incident analysis. It uses AWS for incident detection and a local LLM for cost-efficient, private analysis.

## Architecture

```mermaid
flowchart TD
    A[GitHub] --> B[Jenkins CI/CD]
    B --> C[Docker build and pytest]
    C --> D[Local Kubernetes / kind]
    C -->|Manual image publication| E[Amazon ECR]
    E -->|Manual deployment| F[Amazon EC2 / Docker]
    F --> G[CloudWatch Logs]
    G --> H[404 metric filter and alarm]
    H --> I[AWS Lambda]
    I --> J[Sanitized incident evidence]
    J --> K[Local Python worker]
    K --> L[Ollama / Llama 3.2]
    L --> M[AI incident report]
```

## Technologies

Python, FastAPI, pytest, GitHub, Docker, Jenkins, Kubernetes, kind, Linux, AWS IAM, ECR, EC2, CloudWatch, Lambda, Ollama, Llama 3.2.

## Verified milestones

- FastAPI health endpoint and automated pytest test.
- Jenkins build and test stages with Git polling and automatic local Kubernetes rollout.
- Two ready Kubernetes replicas after Jenkins build 4.
- Tested ARM64 Docker image `ci-4` published to private ECR and deployed on EC2.
- CloudWatch application logs, HTTP 404 metric filter and alarm verified.
- CloudWatch alarm automatically invoked Lambda and captured sanitized evidence.
- Local Llama 3.2 worker generated two incident reports, including one while continuously monitoring.
- Health endpoint remained healthy after the controlled incident test.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m pytest -q
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Visit `http://127.0.0.1:8000/health`.

## CI/CD and Kubernetes

Configure a Jenkins Pipeline job using this repository and `Jenkinsfile`. Create the local kind cluster with `kind create cluster --name cloudops-ai` before running the pipeline. Jenkins builds the image, runs tests and rolls out to Kubernetes.

## AWS incident demo

1. Publish a tested ARM64 image to private ECR and deploy it on an Amazon Linux EC2 instance using an IAM role with ECR read access and CloudWatch logging permissions.
2. Configure the Docker awslogs driver with log group `/cloudops-ai/application` and stream `ec2-cloudops-ai`.
3. Configure a CloudWatch metric filter for `"404 Not Found"`, namespace `CloudOpsAI`, metric `HTTP404Count`, value 1 and default 0.
4. Create an alarm for Sum >= 1 over one minute, missing data not breaching.
5. Deploy `aws/lambda_function.py` as `cloudops-incident-analyzer` with CloudWatch Logs read and Lambda logging permissions. Configure the alarm to invoke it with a scoped resource policy.
6. On the Mac, authenticate to AWS CLI using the `cloudops` profile, install Ollama, and run:

```bash
ollama pull llama3.2:3b
python incident_worker.py --watch
```

7. From EC2, intentionally request a nonexistent route: `curl -i http://127.0.0.1:8000/demo-incident`. Observe the alarm, Lambda invocation, and AI report. Press Ctrl+C to stop the worker.

## Demo result

The controlled 404 requests triggered CloudWatch and Lambda. The local LLM produced likely-cause and troubleshooting suggestions from sanitized evidence. The service remained healthy. This was a simulated missing-route incident, not a production outage.

## Security, cost and limitations

- SSH restricted to the operator IP, private application binding, IAM roles and encrypted EBS storage.
- No access keys or raw log reports committed to Git.
- Bedrock inference was unavailable due to a zero account quota; Ollama provides the working AI path without model API fees.
- AI reports are advisory only, with no automatic remediation. The worker runs while the Mac is online and reads a bounded recent incident window.
- EC2 stopped after the demo; log retention set to seven days. EBS, ECR, metrics and alarms may still incur charges.

