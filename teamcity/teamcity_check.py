import requests, json, os, sys
from datetime import datetime


##-----------//-----------##
tc_token, webhook_teams = None, None
url = "https://teamcity.your_domain/app/rest/builds"
branch = "master"
tokens_fp = sys.argv[sys.argv.index("--token_path") + 1]
##-----------//-----------##

scr_folder = os.path.abspath(__file__)
cur_f = os.path.dirname(scr_folder).replace("\\", "/")

def tokens_parse(fp):
    with open(f"{fp}", "r", encoding="utf-8") as inp1:
        tokens = json.load(inp1)
        return tokens
    
# Defining tokens for requests from config file
token_data = tokens_parse(tokens_fp)
tc_token, webhook_teams = token_data["teamcity"], token_data["teams"]


# Build types we are interested in. For adding a new one just open desired build and copy text after https://teamcity.wargaming.net/buildConfiguration/ (without ?mode= in the end).
# E.g. for "https://teamcity.your_domain/buildConfiguration/BuildBinaries_Windows?mode=branches#all-projects" you need to pick "BuildBinaries_Windows"
build_types = [
    "Deployment_Server02", 
    "GameClient_BuildClientFullMapPackMultiplatform",
    "BuildBinariesWindowsReleaseNoAssert",
    "BuildBinariesXboxSeriesRelease", 
    "BuildBinariesPS5Release"
    ]

# Teamcity request headers
headers = {
  "Accept": "application/json",
  "Authorization": f"Bearer {tc_token}"
}

# Iterating all builds from build_types > Getting latest build for each type > Adding data from each of this builds to a separate dictionary
checked = []
for b in build_types:
    tmp_d = {"url": None, "date": None, "status": None, "build_type": None}
    request_t = f"branch:{branch},buildType:{b}"
    params = {
        'locator': request_t
            }
    response = requests.request("GET", url, headers=headers, params=params)
    tmp_d["build_type"] = b
    a = json.loads(response.text)
    if a['build']:
        a = a['build'][0]
        tmp_d["date"] = a['finishOnAgentDate'][:a['finishOnAgentDate'].index("T")]
        tmp_d["status"] = a['status']
        tmp_d["url"] = a['webUrl']
        
    else:
        print(f"No builds for {b}")
    checked.append(tmp_d)

# Plain card template which will be used below
card = {
  "$schema": "http://adaptivecards.io/schemas/adaptive-card.json",
  "type": "AdaptiveCard",
  "version": "1.4",
  "msteams": {
    "width": "full"
    },
  "body": []
}

# MS Teams response header
headers1 = {"Content-Type": "application/json"}

# Fillng our adaptive card with builds and their statuses. They can be in FAILURE \ SUCCESS \ NONE state.
# NONE = no builds were received from teamcity (probably they weren't run or were stopped)
for c in checked:
    build_info = f'NONE - [{c["build_type"]}](https://teamcity.your_domain/buildConfiguration/{c["build_type"]})'
    if c["status"] != None:
        dat = datetime.strftime(datetime.strptime(c['date'], "%Y%m%d"), "%d.%m.%y")
        build_info = f'{c["status"]} ({dat}) - [{c["build_type"]}]({c["url"]})'
        
    card_tmplt = {
      "type": "TextBlock",
      "text": build_info,
      "weight": "Default",
      "size": "Medium",
      "color": "good" if c['status'] == 'SUCCESS' else 'attention',
      "wrap": True,
      "horizontalAlignment": "Left"
    }
    card['body'].append(card_tmplt)

# Sending adaptive card from above to MS Teams via Workflows App and webhook_teams
try:
    response2 = requests.post(webhook_teams, data=json.dumps(card), headers=headers1)
    response2.raise_for_status()
    print("Message sent successfully!")
    print(response2.status_code)
except requests.exceptions.RequestException as e:
    print(f"Error: {e}")