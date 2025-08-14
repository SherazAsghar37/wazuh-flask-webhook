#!/var/ossec/framework/python/bin/python3.10
# Modified script to send Wazuh alerts to different Slack channels based on alert levels.

import json
import sys
import time
import os
import requests

# Define your webhooks here
url = "http://192.168.1.101:5000/wazuh-data/alert"

debug_enabled = False
pwd = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
json_alert = {}
now = time.strftime("%a %b %d %H:%M:%S %Z %Y")
log_file = '{0}/logs/integrations.log'.format(pwd)

def main(args):
    debug("# Starting")
    
    # Read args
    alert_file_location = args[1]
    
    debug("# File location")
    debug(alert_file_location)
    
    # Load alert. Parse JSON object.
    with open(alert_file_location) as alert_file:
        json_alert = json.load(alert_file)
    
    debug("# Processing alert")
    debug(json_alert)
    
    debug("# Generating message")
    msg = generate_msg(json_alert)
    debug(msg)
    
    # Determine the webhook URL based on the alert level
    level = json_alert['rule']['level']
    debug(f"# Selected webhook level : {level}")
    debug("# Sending message")
    send_msg(msg)

def debug(msg):
    if debug_enabled:
        msg = "{0}: {1}\n".format(now, msg)
        print(msg)
        with open(log_file, "a") as f:
            f.write(msg)
            f.close()

def generate_msg(alert):
    level = alert['rule']['level']

    if level <= 4:
        color = "good"
    elif 5 <= level <= 9:
        color = "warning"
    else:
        color = "danger"

    msg = {
        'color': color,
        'pretext': "WAZUH Alert",
        'title': alert['rule'].get('description', "N/A"),
        'text': alert.get('full_log', ''),  
        'fields': []
    }

    if 'agent' in alert:
        msg['fields'].append({
            "title": "Agent",
            "value": "({0}) - {1}".format(alert['agent']['id'], alert['agent']['name']),
        })
    if 'agentless' in alert:
        msg['fields'].append({
            "title": "Agentless Host",
            "value": alert['agentless']['host'],
        })
    
    msg['fields'].append({"title": "Location", "value": alert['location']})
    msg['fields'].append({
        "title": "Rule ID",
        "value": "{0} _(Level {1})_".format(alert['rule']['id'], level),
    })

    msg['ts'] = alert['id']
    attach = {'attachments': [msg]}

    return json.dumps(alert)

def send_msg(msg):
    headers = {'content-type': 'application/json', 'Accept-Charset': 'UTF-8'}
    res = requests.post(url, data=msg, headers=headers)
    debug(res)

if __name__ == "__main__":
    try:
        if len(sys.argv) >= 2:
            debug_enabled = (len(sys.argv) > 2 and sys.argv[2] == 'debug')
        else:
            sys.exit(1)
        
        main(sys.argv)

    except Exception as e:
        debug(str(e))
        raise