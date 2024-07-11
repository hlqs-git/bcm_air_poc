import os
import sys
import json
import yaml

#filePath = 'user-data.txt'
filePath = 'cloud-config-new.txt'

#with open(filePath, "r+") as file:
#   #read the file contents
#    file_contents = file.read()
#    text_pattern = re.compile(re.escape(text), flags)
#    file_contents = text_pattern.sub(subs, file_contents)
#    file.seek(0)
#    file.truncate()
#    file.write(file_contents)

#instanceId = getInstanceId()
#stream = file(filePath', 'r')
with open(filePath, "r+") as file:
    file_contents = file.read()
#    dict = yaml.load_all(file_contents)
    dict = yaml.safe_load(file_contents)
    print(dict)
    for key in dict:
#        print(key)
        if key == "runcmd":
            print(f"{key} : {dict[key]}")
#        else:
#            print("no")