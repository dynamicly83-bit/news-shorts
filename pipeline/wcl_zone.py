s = open("pipeline/wcl_compare.py").read(); exec(s[:s.index("seen = set()")])
for z in gql("query{worldData{zones{id name encounters{id name}}}}", "z")["worldData"]["zones"]: print(z)
