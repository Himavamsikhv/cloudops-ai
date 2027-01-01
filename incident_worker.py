import argparse
import json
import subprocess
import time
from pathlib import Path
from urllib.request import Request, urlopen

REPORTS = Path('incident-reports.jsonl')


def process_incidents():
    seen = set()
    if REPORTS.exists():
        seen = {json.loads(line)['incident_id']
                for line in REPORTS.read_text().splitlines() if line}

    command = [
        'aws', 'logs', 'filter-log-events',
        '--log-group-name', '/aws/lambda/cloudops-incident-analyzer',
        '--filter-pattern', '"pending_local_analysis"',
        '--start-time', str(int(time.time() * 1000) - 3600000),
        '--profile', 'cloudops', '--region', 'us-east-1',
        '--output', 'json', '--no-cli-pager'
    ]
    data = json.loads(subprocess.check_output(command, text=True))

    for event in data.get('events', []):
        try:
            incident = json.loads(event['message'])
        except json.JSONDecodeError:
            continue
        if incident.get('status') != 'pending_local_analysis':
            continue
        incident_id = incident['incident_id']
        if incident_id in seen:
            continue

        evidence = incident['evidence']
        prompt = (
            'Analyze this DevOps incident using only the evidence. '
            'Explain likely cause, impact, and safe troubleshooting. '
            'Distinguish HTTP 404 from a server outage. State uncertainty.\n'
            + json.dumps(evidence)
        )
        payload = json.dumps({
            'model': 'llama3.2:3b', 'prompt': prompt,
            'stream': False, 'options': {'temperature': 0.2, 'num_predict': 300}
        }).encode()
        request = Request('http://127.0.0.1:11434/api/generate',
                          data=payload,
                          headers={'Content-Type': 'application/json'})
        with urlopen(request, timeout=120) as response:
            analysis = json.load(response)['response']

        report = {'incident_id': incident_id, 'evidence': evidence,
                  'model': 'llama3.2:3b', 'analysis': analysis}
        with REPORTS.open('a') as file:
            file.write(json.dumps(report) + '\n')
        seen.add(incident_id)
        print(json.dumps(report, indent=2), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--watch', action='store_true')
    args = parser.parse_args()
    process_incidents()
    while args.watch:
        time.sleep(30)
        process_incidents()
