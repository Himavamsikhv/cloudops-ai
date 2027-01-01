import boto3
import json
import time

logs = boto3.client('logs', region_name='us-east-1')


def lambda_handler(event, context):
    state = event.get('alarmData', {}).get('state', {}).get('value')
    if state != 'ALARM':
        return {'status': 'ignored'}

    data = logs.filter_log_events(
        logGroupName='/cloudops-ai/application',
        logStreamNames=['ec2-cloudops-ai'],
        filterPattern='"404 Not Found"',
        startTime=int(time.time() * 1000) - 900000,
        limit=50
    )
    events = data.get('events', [])
    evidence = {
        'service': 'CloudOps AI',
        'image': 'ci-4',
        'http_status': 404,
        'sample_errors': len(events),
        'demo_route_matches': sum(
            'GET /demo-incident HTTP/' in e['message']
            for e in events
        )
    }
    result = {
        'status': 'pending_local_analysis' if events else 'no_evidence',
        'incident_id': context.aws_request_id,
        'evidence': evidence
    }
    print(json.dumps(result))
    return result
