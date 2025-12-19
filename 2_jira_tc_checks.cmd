cd %~dp0
python ./teamcity/teamcity_check.py --token_path ./teamcity/configs/tokens.json
python ./jira/jira_check.py --token_path ./teamcity/configs/tokens.json