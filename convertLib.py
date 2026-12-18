import base64, zlib, os, typing, shutil, itertools, json

keyList_levelInfo = {
    "k8":"Song ID",
    "k14":"Verified",
    "k16":"Version",
    "k18":"Attempts",
    "k23":"Length",
    "k42":"Original",
    "k45":"Song ID",
    #k47 true
    #k48 object count, 69 high object
    "k64":"Coins",
    "k65":"Coins Verified", #61-63 for each
    "k80":"Editor Time",
    "k81":"Editor Time on Copy",
    "k84":"Folder",
    "k85":"Clicks on Best Attempt",
    "k86":"Time on Best Attempt",
    "k88":"Level Progresses",
    "k91":"Locked Editor Layers",
    "k93":"Unlimited Objects",
    "k95":"Time on verification",
    "k101":"Saved Camera Positions",
    "k104":"Song List",
    "k105":"SFX List",
    "k107":"Best Time",
    "k108":"Best Points",
    "k109":"All Best Times",
    "k110":"All Best Points",
    "k115":"Time on Best Time",
    "k116":"Time on Best Points",
    "k117":"Clicks on Best Time",
    "k118":"Clicks on Best Points",
    "k119":"Inputs on Best Time",
    "k120":"Inputs on Best Points",
    "k121":"Coins on Best Time",
    "k122":"Coins on Best Points",
}


def encodegmd(infile:str, outfile:str) -> None:
    encodegmdStr(open(infile, 'r').read(), outfile)

def encodegmdStr(inputfile:str, outfile:str) -> None: 
    outputfile = open(outfile, 'w')
    step1 = ""
    
    if inputfile.find("<plist") != -1:
        findIndex = inputfile[inputfile.find("<plist"):].find(">") + inputfile.find("<plist")
        dictStart = inputfile[inputfile.find("<d"):].find(">") + inputfile.find("<d")
        step1 = inputfile[:findIndex].rstrip(" ") + ' vicdash="yes">'
        if inputfile.find("<k>kCEC</k>") != -1:
            step1 += inputfile[findIndex+1:]
        else: 
            step1 += inputfile[findIndex+1:dictStart+1] + "<k>kCEK</k><i>4</i>" + inputfile[dictStart+1:]
    else:
        step1 = '<?xml version="1.0"?><plist version="1.0" gjver="2.0" vicdash="yes">'
        if inputfile.find("<k>kCEC</k>") != -1:
            step1 += inputfile + '</plist>'
        else:
            dictStart = inputfile[inputfile.find("<d"):].find(">") + inputfile.find("<d")
            step1 += inputfile[:dictStart+1] + "<k>kCEK</k><i>4</i>" + inputfile[dictStart+1:] + '</plist>'
        step1 = step1.replace("<d>","<dict>").replace("</d>","</dict>")
    
    step2 = zlib.compress(step1.encode(),wbits=31)
    step3 = base64.urlsafe_b64encode(step2).decode()
    
    outputfile.write(step3)

def parseLevelData(objectString:str) -> tuple[dict[str,str], list[dict[int,str]], list[dict[str,str]]]:
    objectArray = list(map(lambda x: x.split(","), objectString.split(";")))
    
    levelDetails = {k:v for k,v in zip(objectArray[0][::2],objectArray[0][1::2])}
    objects = [{int(k):v for k,v in zip(ob[::2],ob[1::2])} for ob in objectArray[1:] if all([not (v=="31" and k=="1") for k,v in zip(ob[::2],ob[1::2])]) and len(ob) > 1]
    startPos = [{k:v for k,v in zip(ob[::2],ob[1::2]) if k!="1"} for ob in objectArray[1:] if any([(v=="31" and k=="1") for k,v in zip(ob[::2],ob[1::2])]) and len(ob) > 1]
    
    return levelDetails, objects, startPos

def encodeParsedLevelData(lvlDetails:dict[str,str], lvlData:list[dict[int,str]], startpos:list[dict[str,str]]) -> str:
    for i in startpos: i["1"] = "31"
    return ";".join(map(lambda x:",".join(itertools.chain.from_iterable([[str(k),v] for k,v in x.items()])), [lvlDetails] + lvlData + startpos))

def encodeLevelData(data:list[dict[int,str]]) -> str:
    return ";".join(map(lambda x:",".join(itertools.chain.from_iterable([[str(k),v] for k,v in x.items()])), data))


def getkeyValueslevelData(leveldata:str) -> dict:
    endFlag = True
    keyValues = {}
    while endFlag:
        if leveldata.find(f"<k>") == -1: endFlag = False
        else:
            leveldata = leveldata[leveldata.find(f"<k>")+3:]
            keyName = leveldata[:leveldata.find("</k>")]
            step1 = leveldata[leveldata.find(f"</k>")+4:]
            step2 = step1[step1.find(f">")+1:]
            keyValue = step2[:step2.find(f"</")]
            keyValues[keyName] = keyValue
    return keyValues

def makeLevelInfoFolder(foldername:str, levelInfo:dict) -> None:
    if os.path.isdir(foldername): shutil.rmtree(foldername)
    os.mkdir(foldername)
    
    if "k2" in levelInfo.keys(): open(f"{foldername}/levelName.txt","w").write(levelInfo["k2"])
    if "k3" in levelInfo.keys(): open(f"{foldername}/levelDesc.txt","w").write(base64.urlsafe_b64decode(levelInfo["k3"]).decode())
    if "k4" in levelInfo.keys(): 
        step1 = base64.urlsafe_b64decode(levelInfo["k4"])
        step2 = zlib.decompress(step1, 15 | 32).decode()
        
        step3 = step2.split(";")
        open(f"{foldername}/levelDetails.txt","w").write(step3[0])
        
        levelObjects = ";".join(step3[1:])
        open(f"{foldername}/levelObjects.txt","w").write(levelObjects)
        
        levelDetails, objects, startPos = parseLevelData(step2)
        json.dump(levelDetails, open(f"{foldername}/levelDetails.json","w",encoding="utf-8"))
        json.dump(objects, open(f"{foldername}/levelObjects.json","w",encoding="utf-8"))
        json.dump(startPos, open(f"{foldername}/levelStartpos.json","w",encoding="utf-8"))
        
    def setv(key,val): levelStartInfo[keyList_levelInfo[key]] = val
    def setvint(key,defa=0): setv(key, int(levelInfo[key]) if key in levelInfo.keys() else defa)
    def setvfloat(key,div=1,defa=0): setv(key, round(int(levelInfo[key])/div,5) if key in levelInfo.keys() else defa)
    def setvbool(key,defa=False): setv(key, (levelInfo[key]=="<t />" or levelInfo[key]=="<t/>") if key in levelInfo.keys() else defa)
    def setvfloattlist(key,div=1): setv(key, (list(map(lambda x: round(int(x)/div,5),levelInfo[key].split(",")))) if key in levelInfo.keys() else [])
    def setvintlist(key): setv(key, (list(map(int,levelInfo[key].split(",")))) if key in levelInfo.keys() else [])
    
    levelStartInfo = {}
    
    #song
    if "k45" in levelInfo.keys(): setv("k45",int(levelInfo["k45"]))
    elif "k8" in levelInfo.keys(): setv("k8", int(levelInfo["k8"])*-1)
    else: setv("k8", -1)
    
    setvbool("k14") #verified
    setvint("k16") #version
    setvint("k18") #attempts
    setvint("k23") #length
    setvint("k42") #original
    
    coinsNum = int(levelInfo["k64"]) if "k64" in levelInfo.keys() else 0
    coinsArray = []
    setv("k64", coinsNum) #coins
    if coinsNum >= 1:
        coinsArray.append((levelInfo["k61"]=="<t />" or levelInfo["k61"]=="<t/>") if "k61" in levelInfo.keys() else False)
    if coinsNum >= 2:
        coinsArray.append((levelInfo["k62"]=="<t />" or levelInfo["6k2"]=="<t/>") if "k62" in levelInfo.keys() else False)
    if coinsNum >= 3:
        coinsArray.append((levelInfo["k63"]=="<t />" or levelInfo["k63"]=="<t/>") if "k63" in levelInfo.keys() else False)
    setv("k65", coinsArray) #coins verified
    
    setvint("k80"); setvint("k81") #editor time
    setvint("k84") #folder
    
    setvint("k85"); setvint("k86") #clicks, time on pb
    
    setvintlist("k91") #locked editor layers
    setvbool("k93") #unlimited objs
    
    setvfloat("k95",240) #verification time
    
    cameraPosArray = (list(map(int,levelInfo["k101"].split(",")))) if "k101" in levelInfo.keys() else []
    setv("k101", [[cameraPosArray[i],cameraPosArray[i+1]] for i in range(0,len(cameraPosArray),2)]) #stored carmera pos
    
    setvintlist("k104"); setvintlist("k105") #song, sfx list
    
    setvfloat("k107",1000); setvint("k108") #best time and points
    setvfloattlist("k109",1000); setvintlist("k110") #best times and points
    setvfloat("k116",240); setvint("k117"); setvint("k118"); setvint("k119"); setvint("k120") #other info for best time and points
    
    json.dump(levelStartInfo, open(f"{foldername}/levelInfo.json","w",encoding="utf-8"),indent=4)

def assembleDatagdlvl(infile:str,outfile:str) -> None:
    encodegmdStr(assembleDataGMDContents(infile),outfile)

def assembleDataGMD(infile:str, outfile:str) -> None:
    open(outfile, 'w').write(assembleDataGMDContents(infile))

def assembleDataGMDContents(infile:str) -> str: 
    outputfile = ""
    outputfile += ("<d>")
    
    def writeint(key,val) -> None: 
        nonlocal outputfile
        if val != 0: outputfile += (f"<k>{key}</k><i>{int(val)}</i>")
    def writestr(key,val) -> None:
        nonlocal outputfile
        if val != "": outputfile += (f"<k>{key}</k><s>{val}</s>")
    def writebool(key,val) -> None: 
        nonlocal outputfile
        if val: outputfile += (f"<k>{key}</k><t />")
    
    if os.path.isfile(f"{infile}/levelName.txt"): writestr("k2", open(f"{infile}/levelName.txt").read())
    
    if os.path.isfile(f"{infile}/levelDesc.txt"): writestr("k3",base64.urlsafe_b64encode(open(f"{infile}/levelDesc.txt").read().encode()).decode())
    
    if os.path.isfile(f"{infile}/levelInfo.json"):
        levelInfo = json.load(open(f"{infile}/levelInfo.json",encoding="utf-8"))
        def wi(key,mult=1) -> None: 
            if keyList_levelInfo[key] in levelInfo.keys(): writeint(key,round(levelInfo[keyList_levelInfo[key]]*mult))
        def wil(key,mult=1) -> None: 
            if keyList_levelInfo[key] in levelInfo.keys() and len(levelInfo[keyList_levelInfo[key]]) != 0: writestr(key,",".join(map(lambda x: str(round(x*mult)),levelInfo[keyList_levelInfo[key]])))
        def ws(key) -> None: 
            if keyList_levelInfo[key] in levelInfo.keys(): writestr(key,levelInfo[keyList_levelInfo[key]])
        def wb(key) -> None: 
            if keyList_levelInfo[key] in levelInfo.keys(): writebool(key,levelInfo[keyList_levelInfo[key]])
        
        songID = levelInfo[keyList_levelInfo["k8"]] if keyList_levelInfo["k8"] in levelInfo.keys() else -1
        if songID > 0: writeint("k45",songID)
        else: writeint("k8",songID *-1)
        
        writebool("k13", True) #is editable
        wb("k14") #verified
        wi("k16") #version
        wi("k18") #attempts
        writeint("k21",2) # level type (local)
        wi("k23") #length
        wi("k42") #original
        
        writebool("k47", True) #edited outside editor
        writeint("k50",51) # binaryversion
        
        coinsNum = levelInfo[keyList_levelInfo["k64"]] if keyList_levelInfo["k64"] in levelInfo.keys() else 0
        coinsArray = levelInfo[keyList_levelInfo["k65"]]
        if len(coinsArray) > min(coinsNum,3): coinsArray = coinsArray[:coinsNum]
        elif len(coinsArray) < min(coinsNum,3): coinsArray = coinsArray + [False]*(len(coinsArray)-coinsNum)
        
        writeint("k64", coinsNum) #coins
        if coinsNum >= 1:
            writebool("k61",coinsArray[0])
        if coinsNum >= 2:
            writebool("k62",coinsArray[1])
        if coinsNum >= 3:
            writebool("k63",coinsArray[2])
        writebool("k65", all(coinsArray)) #coins verified
        
        wi("k80"); wi("k81") #editor time
        wi("k84") #folder
        
        wi("k85"); wi("k86") #clicks, time on pb
        
        wil("k91") #locked editor layers
        wb("k93") #unlimited objs
        
        wi("k95",240) #verification time
        
        cameraPosArray = levelInfo[keyList_levelInfo["k101"]] if keyList_levelInfo["k101"] in levelInfo.keys() else []
        writestr("k101", ",".join(itertools.chain.from_iterable(cameraPosArray))) #stored carmera pos
        
        wil("k104"); wil("k105") #song, sfx list
        
        bestTime = levelInfo[keyList_levelInfo["k107"]] if keyList_levelInfo["k107"] in levelInfo.keys() else 0
        writeint("k107",round(bestTime*1000)); wi("k108") #best time and points
        wil("k109",1000); wil("k110") #best times and points
        writeint("k115",round(bestTime*240)); wi("k116",240); wi("k117"); wi("k118"); wi("k119"); wi("k120") #other info for best time and points
    elif os.path.isfile(f"{infile}/levelSong.txt"):
        levelSong = int(open(f"{infile}/levelSong.txt",encoding="utf-8").read())
        if levelSong < 0: writeint("k8", levelSong*-1)
        else: writeint("k45", levelSong)
        
    _isf=os.path.isfile
    if (_isf(f"{infile}/levelDetails.txt") or _isf(f"{infile}/levelDetails.json")) and (_isf(f"{infile}/levelObjects.txt") or _isf(f"{infile}/levelObjects.json")): 
        levelStrings = []
        objectCount = 0
        
        if _isf(f"{infile}/levelDetails.json"):
            levelStrings.append(encodeLevelData([json.load(open(f"{infile}/levelDetails.json",encoding="utf-8"))]))
        else:
            levelStrings.append(open(f"{infile}/levelDetails.txt").read())
                                
        if _isf(f"{infile}/levelObjects.json"):
            levelObjects = json.load(open(f"{infile}/levelObjects.json",encoding="utf-8"))
            objectCount += len(levelObjects)
            levelStrings.append(encodeLevelData(levelObjects))
        else: 
            levelObjects = open(f"{infile}/levelObjects.txt").read()
            objectCount = levelObjects.count(";")+1
            levelStrings.append(levelObjects)

        if _isf(f"{infile}/levelStartpos.json"):
            startposes = json.load(open(f"{infile}/levelStartpos.json",encoding="utf-8"))
            for i in startposes: i["1"] = "31"
            objectCount += len(startposes)
            levelStrings.append(encodeLevelData(startposes))
            
        writeint("k48", objectCount)
        writebool("k69", objectCount > 40000)
        step1 = zlib.compress(";".join(levelStrings).encode(),wbits=31)
        step2 = base64.urlsafe_b64encode(step1).decode()
        writestr("k4", step2)
        
    outputfile += ("</d>")
    
    return outputfile
    
def retrieveLevelDataGMD(infile:str, outfile:str) -> None: 
    inputfile = open(infile, 'r').read()

    levelInfo = getkeyValueslevelData(inputfile)

    makeLevelInfoFolder(outfile, levelInfo)
    
def retrieveLevelDatagdlvl(infile:str, outfile:str) -> None: 
    inputfile = open(infile, 'r').read()
    
    step1 = base64.urlsafe_b64decode(inputfile)
    step2 = zlib.decompress(step1, 15 | 32).decode()
    
    levelInfo = getkeyValueslevelData(step2)
    makeLevelInfoFolder(outfile, levelInfo)

def decodegdlvl(infile:str, outfile:str) -> None: 
    outputfile = open(outfile, 'w')
    inputfile = open(infile, 'r').read()
    
    step1 = base64.urlsafe_b64decode(inputfile)
    step2 = zlib.decompress(step1, 15 | 32).decode()
    step3 = step2[min(step2.find("<dict>"),step2.find("<d>")):max(step2.rfind("</dict>")-7,step2.rfind("</d>"))-4].replace("<dict>","<d>").replace("<d />", "</d>") + "</d>"
    outputfile.write(step3)
    
conversionInfo = {
    "E":["gmd2gdlvl", encodegmd, ".gmd", ".gdlvl"],
    "D":["gdlvl2gmd", decodegdlvl, ".gdlvl", ".gmd"],
    "GF":["gmd2folder", retrieveLevelDataGMD, ".gmd", ""],
    "LF":["gdlvl2folder", retrieveLevelDatagdlvl, ".gdlvl", ""],
    "FG":["folder2gmd", assembleDataGMD, "", ".gmd"],
    "FL":["folder2gdlvl", assembleDatagdlvl, "", ".gdlvl"],
    }