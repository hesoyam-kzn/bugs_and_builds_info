import json, sys

# common_params = {"branchName": "feature/CWDEV-51789-sync-with-corex-0.9.17", "comment": {"text": "auto-trigger for 0.9.17 sync-branch"}}
branch_name = input("Please specify your branch name (Default: 'master'):\n")
comment = input("Please specify comment (Default: 'auto-trigger'):\n") 
common_params = {"branchName": "master" if not branch_name else branch_name, "comment": {"text": comment if comment else 'auto-trigger'}}

# Adding non head commit revision to our config
# Commented part because hash only doesn't make all parameters with SHA work the same way, they take different values despite that 
# Better investigate how can we control both params as it work in manual start via UI
# + TODO: add this has_par to common params or to every commit via bool (e.g. non_head_commit = False)

# hash = input('Please specify commit SHA:\n')
# hash_par = {
#         "name": "hash",
#         "value": r"%build.vcs.number%" if not hash else hash
#       }
# common_params

config_file = sys.argv[1]

configs = {
    1: {
		"buildType": {
			"id": "build_id_0"
		},
		"branchName": "master",
		"comment": {
			"text": "your comment"
		}
	},
	2: {
		"buildType": {
			"id": "build_id_1"
		},
		"branchName": "master",
		"comment": {
			"text": "your comment"
		}
	}
}

for c in configs:
    for k,v in common_params.items():
        configs[c][k] = v

with open(config_file, "w", encoding="utf-8") as out1:
    a = json.dump(configs, out1, indent="\t")
    print("Created config file")