import requests, json, sys, os
import subprocess
from time import sleep


##-----------//-----------##
tc_token= None
url = "https://teamcity.your_domain/app/rest/buildQueue"
webhook_teams = None
tokens_fp, mode, trigger_config = sys.argv[sys.argv.index("--token_path") + 1], sys.argv[sys.argv.index("--mode") + 1], sys.argv[sys.argv.index("--config") + 1]
script_path = os.path.abspath(__file__)
script_folder = os.path.dirname(script_path).replace('\\', '/')
# cureent_path = os.getcwd().replace('\\', '/')
config_for_modification = f"{script_folder}/configs/config.json"
##-----------//-----------##


def tokens_parse(fp):
    with open(fp, "r", encoding="utf-8") as inp1:
        tokens = json.load(inp1)
        return tokens
    

def trigger_builds(param1, param2, param3, mode):
    ma = "\033[35m"
    n = "\033[0m"
    selected = False
    if mode =="ui":
        while not selected:
            resultt = input(f"\nSelected common params:\nBranch: {ma}{param1}{n}\nBuildsCount: {ma}{param2}{n}\nConfig: {ma}{param3}{n}\n\n\033[31mDo you want to continue? 'Y/N' \033[0m")
            if resultt.lower() == "y":
                print(f"\033[32mStarting triggering buils...{n}")
                selected = True
                return True
            elif resultt.lower() == "n":
                print(f"\033[34mBreaking session, builds won't start{n}")
                selected = True
                return False
            else:
                print(f"\033[34m\033[5mOnly Y or N is applicale, please try again...\n{n}{n}")
                sleep(0.5)
                continue
    return True


# Defining tokens for requests from config file
token_data = tokens_parse(tokens_fp)
tc_token, webhook_teams = token_data["teamcity"], token_data["teams"]

# Teamcity request headers
headers = {
  "Accept": "application/json",
  "Authorization": f"Bearer {tc_token}",
  "Content-Type": "application/json"
}


# TODO: we can put build id + buildtype into dictionary and send the whole list of triggered jobs into MS teams
collenction = {}

if __name__ == "__main__":
    # Build types we are interested in. For adding a new one just open desired build and copy text after https://teamcity.wargaming.net/buildConfiguration/ (without ?mode= in the end).
    # E.g. for "https://teamcity.your_domain/buildConfiguration/BuildBinaries_Windows?mode=branches#all-projects" you need to pick "BuildBinaries_Windows"
    if mode == "ui":    
        create_config = True if input("Do you want to update config? 1 - Yes, 2 - No:\n") == "1" else False
        if create_config:
            # Adding default params
            print("Updating config")
            subprocess.run(["python", "./teamcity/teamcity_create_config.py", config_for_modification])
        else:
            print("Config update skipped")
        

    # Iterating all builds from build_types > Getting latest build for each type > Adding data from each of this builds to a separate dictionary
    with open(trigger_config, "r", encoding="utf-8") as inp1:
        builds = json.load(inp1)
        n = 1
        
        if trigger_builds(builds["1"].get("branchName", "default"), len(builds), inp1.name, mode):
            for build in builds.values():
                try:
                    response = requests.post(url, headers=headers, json=build)
                    response.raise_for_status()
                    print(f"{n}) Build {build['buildType']['id']} was queued. Status: {response.status_code}")
                    # a = json.loads(response.text)
                    # collenction[build['buildType']['id']] = a['id']
                    n += 1
                except requests.exceptions.RequestException as e:
                    print(f'Error {e} has been occured')
                    print(f"{n}) Build {build['buildType']['id']} FAILED")
                    n += 1
            if mode == "ui":
                input(f"\n FINISHED. All builds were triggered, builds count: {n-1}\nPlease, press any key to close...")
            else:
                print(f"\n FINISHED. All builds were triggered, builds count: {n-1}")
        else:
            if mode == "ui":
                input("Queue interrupted...")
            else:
                print("Queue interrupted...")
