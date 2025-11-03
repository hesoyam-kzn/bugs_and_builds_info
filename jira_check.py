import requests, json
from datetime import datetime

# Script params
##-----------//-----------##
# Jira url
url = "http://%your_url%/rest/api/2/search"
# MS Teams webhook for posting an adaptive card into your channel. Generates via Workflows app.
webhook_url = ""
# Token for jira Bearer authorization.
token = ""
# Version of your product for Jira query + for message
version = "0.9.17"
project = "%your_project%"
jira_url = "https://jira.%your_project%"
##-----------//-----------##

today = datetime.now()
today = today.strftime("%d.%m.%Y")
# Checking changes from past day
query_1day = f"project in ({project}) AND type in (bug, 'User Story') AND fixVersion = {version} and resolution not in ('Cannot Reproduce', 'Duplicate', 'Not a Bug') and status changed TO (closed, verified) after -24h"
# Mofifying query string for link creation.
query_link = query_1day.replace(" ", "%20").replace(",", "%2C").replace("'", "%22")

# Auth for jira
headers = {
  "Accept": "application/json",
  "Authorization": f"Bearer {token}"
}

# Jira params
params = {
    'jql': query_1day,
    'fields': 'summary,status,assignee,updated'
}

# Sending request to Jira
response = requests.request(
   "GET",
   url,
   headers=headers,
   params=params
   
)
a = json.loads(response.text)

# Generating a list of jira issues which have to be reviewed by RQA
tmp_seq = []
links = [j["key"] for j in sorted(a["issues"], key=lambda x: x['fields']['updated'][:x['fields']['updated'].index("T")])]
links = [j["key"] for j in a["issues"]]
for i in a["issues"]:
    tmp_seq.append(f"{jira_url}/browse/{i['key']}")
tmp_seq.sort()

# Generating a text with jira links for adaptive card
text_value = f"**Closed\Verified {version} for {today}:**\n" + "\nCheck only those what above fe949e6 - COREX-21081\n" + "\n".join(f"- [{t}]({jira_url}/browse/{t})" for t in links)

# Creating adaptive card for MS Teams
card = {
  "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
  "type": "AdaptiveCard",
  "version": "1.4",
  "body": [
    {
      "type": "TextBlock",
      "text": text_value,
      "weight": "Bolder",
      "size": "Medium"
    },
    {
      "type": "TextBlock",
      "text": f"Full filter [here]({jira_url}/issues/?jql={query_link})",
      "wrap": True
    }
  ]
}

# MS Teams response header
headers1 = {"Content-Type": "application/json"}

# Sending adaptive card from above to MS Teams via Workflows App and webhook_url
try:
    response2 = requests.post(webhook_url, data=json.dumps(card), headers=headers1)
    response2.raise_for_status()
    print("Message sent successfully!")
    print(response2.status_code)
except requests.exceptions.RequestException as e:
    print(f"Error: {e}")

