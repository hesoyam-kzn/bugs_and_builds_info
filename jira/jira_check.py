import requests, json, sys, os
from datetime import datetime

# Script params
##-----------//-----------##
url = "http://jira.your_domain/rest/api/2/search"
webhook_teams, jira_token = None, None
tokens_fp = sys.argv[sys.argv.index("--token_path") + 1]
t_folder = os.path.abspath(tokens_fp)
version = "1.0"
##-----------//-----------##
scr_folder = os.path.abspath(__file__)
cur_f = os.path.dirname(scr_folder).replace("\\", "/")

def tokens_parse(fp):
    with open(f"{fp}", "r", encoding="utf-8") as inp1:
        tokens = json.load(inp1)
        return tokens
    
# Defining tokens for requests from config file
token_data = tokens_parse(t_folder)
jira_token, webhook_teams = token_data["jira"], token_data["teams"]

today = datetime.now()
today = today.strftime("%d.%m.%Y")
query_1day = f"project in ('Core X') AND type in (bug, 'User Story') AND fixVersion = {version} and resolution not in ('Cannot Reproduce', 'Duplicate', 'Not a Bug') and status changed TO (closed, verified) after -24h"
query_link = query_1day.replace(" ", "%20").replace(",", "%2C").replace("'", "%22")

# Auth for jira
headers = {
  "Accept": "application/json",
  "Authorization": f"Bearer {jira_token}"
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
    tmp_seq.append(f"https://jira.wargaming.net/browse/{i['key']}")
tmp_seq.sort()

# Generating a text with jira links for adaptive card
text_value = f"**Closed\Verified {version} for {today}:**\n" + "\n".join(f"- [{t}](https://jira.wargaming.net/browse/{t})" for t in links)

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
      "text": f"Full filter [here](https://jira.wargaming.net/issues/?jql={query_link})",
      "wrap": True
    }
  ]
}

# MS Teams response header
headers1 = {"Content-Type": "application/json"}

# Sending adaptive card from above to MS Teams via Workflows App and webhook_url
try:
    response2 = requests.post(webhook_teams, data=json.dumps(card), headers=headers1)
    response2.raise_for_status()
    print("Message sent successfully!")
    print(response2.status_code)
except requests.exceptions.RequestException as e:
    print(f"Error: {e}")

