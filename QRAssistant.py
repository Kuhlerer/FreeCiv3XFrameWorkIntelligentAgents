import socket
import threading
import json
import queue
import codecs
import random

"""_summary_: Used to select a research
    inventions: Lists the technologies that are currently available for research.
    inventionsChange: Detects when a technology has been completed by checking for changes in the inventions string.
    rulesetTech: Stores technology information, mainly for calculating research costs.
    costResearch: Stores the current size of the Qualitative Reasoning section.
    round: The current round, used to increase research costs later in the game.
    result: Technology that has been choosen
"""
def qualitativeResearch(inventions,inventionsChange,rulesetTech,costResearch,round):
    choices=[]
    if inventionsChange != inventions:
        for i in range(len(inventions)):
            if inventions[i]=='1':
                costTech=rulesetTech[i].get("cost")
                if costTech==None:
                    choices.append([i,"low"])
                elif costTech < costResearch:
                    choices.append([i,"low"])
                elif costTech < costResearch*2:
                    choices.append([i,"medium"])
                elif costTech >= costResearch*2:
                    choices.append([i,"high"])
                
        choice=None
        if choices:
            if round<30:
                choiceList=[low for low in choices if low[1] in ("low")]
                if choiceList:
                    choice=random.choice(choiceList)
                else:
                    choice=random.choice(choices)
            elif round<70:
                choice=[middle for middle in choices if middle[1] in ("low","medium")]
                if choiceList:
                    choice=random.choice(choiceList)
                else:
                    choice=random.choice(choices)
            else:
                choice=random.choice(choices)
        return choice[0]
    else:
        return None

"""_summary_: chooses for each cities what to produce
    cities: Stores the current city.
    inventions: Lists all researched technologies.
    improvementList: Lists the city’s current improvements.
    cityRuleset: Stores information about each improvement.
    costBuilding: Qualitative criteria for the cost of improvements.
    round: The current round.
    result: Stores the selected action for the city.
"""
def qualitativeCityAction(cities,inventions,improvementList,cityRuleset,costBuilding,round):
    choices=[]
    for i in cities:
        city=i
        possibilites=[]
        improvements=city.get("improvements")
        for n in range(1,73): # for every bit in improvemnts (umwandlung zuerst von bit in zähler, bei 1 bleibt 1 sonst 0 und dann damit setzen)
            buildingBit= improvements[n//8]>>(n%8)&1
            if buildingBit==0:
                reqs=(improvementList[n]).get("reqs")
                fullfilled=True
                for req in reqs:
                    if inventions[req['value']]!=2:
                        fullfilled=False
                        break
                if fullfilled:
                    costImprovement=cityRuleset[n-1].get("cost")
                    if costImprovement==None:
                        possibilites.append([[n,city.get("id"),"building"],"low"])
                    elif costImprovement<costBuilding:
                        possibilites.append([[n,city.get("id"),"building"],"low"])
                    elif costImprovement<2*costBuilding:
                        possibilites.append([[n,city.get("id"),"building"],"medium"])
                    else:
                        possibilites.append([[n,city.get("id"),"building"],"high"])
                          
        if possibilites:
            if round<30:
                choiceList=[low for low in possibilites if low[1] in ("low")]
                if choiceList:
                    choice=random.choice(choiceList)
                else:
                    choice=random.choice(possibilites)
            elif round<70:
                choice=[middle for middle in possibilites if middle[1] in ("low","medium")]
                if choiceList:
                    choice=random.choice(choiceList)
                else:
                    choice=random.choice(possibilites)
            else:
                choice=random.choice(choiceList)
        return choice[0]
    return None
"""_summary_: chooses where a unit should move, random and if settler if the unit should create a city
    units: array of all units
"""
def unitMove(units):
    choices=[]
  
    for unit in units:
        if unit.get("type")==None:
            buildCity=random.randint(1,10)
            if buildCity==10:
                choices.append({"kind":"actionUnit","value":unit.get("id")})

        else:
            choiceDirection={"up","upRight","downRight","down","leftDown","leftUp"}
            choices.append({"kind":"moveUnit","value":[unit.get("id"),str(random.choice(list(choiceDirection)))]})
    
    return choices

"""_summary_: This thread handles all incoming packets and contains the logic the agent uses to make decisions.
    SocketMITM: Connects to the MitM and reads data.
    queueActions: Collects the actions to be sent to the MitM for the other thread.
"""
def outputRequest(SocketMITM,queueActions):
    validJson=json.JSONDecoder()
    encryption=codecs.getincrementaldecoder("utf-8")()
    
    # buffer für unvollständige Pakete für große Grüße
    buffer=""
    inventionsChange=None
    changedData=None
    cities=None
    costResearch=40
    costBuilding=100
    round=0
    buycost=0
    while True:
        data= SocketMITM.recv(131072)
        if not data:
            break
        buffer+= encryption.decode(data)
        while buffer:
            buffer=buffer.lstrip()
            
            try:
                content,endingSign=validJson.raw_decode(buffer)
            except json.JSONDecodeError:
                break
            jsonData=content
            buffer=buffer[endingSign:]
            if jsonData==changedData:
                break
            else:
                changedData=jsonData
                round+=1
                
                #research choice (each round random)
                costResearch+=2
                researchData=jsonData.get("research")
                rulesetTech=jsonData.get("techRuleset")
                rulesetTechArray=[None]*88
                for i in rulesetTech:
                    rulesetTechArray[i.get("id")]=i
                message=[]
                researchObject=qualitativeResearch(researchData.get("inventions"),inventionsChange,rulesetTechArray,costResearch,round)
                if researchObject!=None:
                    message.append({"kind":"research","value":researchObject})
                inventionsChange=researchData.get("inventions")
                
                #random city action
                costBuilding+=5
                improvementList=jsonData.get("improvements")
                cities=jsonData.get("cities")
                cityRuleset=jsonData.get("improvements")
                rulesetCityArray=[None]*74
                for i in cityRuleset:
                    rulesetCityArray[i.get("id")]=i
                #cityActions=qualitativeCityAction(cities,researchData.get("inventions"),improvementList,cityRuleset,costBuilding,round)
                for i in cities:
                    if i.get("buy_cost")>buycost:
                        cityActions=qualitativeCityAction(cities,researchData.get("inventions"),improvementList,rulesetCityArray,costBuilding,round)
                        if cityActions!=None:
                            message.append({"kind":"cityBuild","value":cityActions})
                    buycost=i.get("buy_cost")
                #random unit moves    
                units=jsonData.get("units")
                unitActions=unitMove(units)
                for unitAction in unitActions:
                    message.append(unitAction)

                #end move
                message.append({"kind":"endTurn","value":"demo"})
                
                #send packets
                queueActions.put(message)
                
"""_summary_: Connects to the MitM, starts a thread to read incoming data, then retrieves items from `queueActions` and sends them to the MitM."""

#Verbindung zum MitM aufbauen
SocketMITM=socket.create_connection(('127.0.0.1',5555),timeout=600)

# queue für Kommunikation Assistant -> Senden
queueActions=queue.Queue()


#zuhören starten
threading.Thread(
    target=outputRequest,
    args=(SocketMITM,queueActions,),
    daemon=True
).start()

#nimmt unseren Input und schickt ihn an den MitM
#Wird aktuell verwendet um die Funktionen zu testen
while True:
    request=queueActions.get()
    try:
        if request is None:
            break
    finally:
        SocketMITM.sendall(json.dumps(request).encode('utf-8'))
        queueActions.task_done()
    