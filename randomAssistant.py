import socket
import threading
import json
import queue
import codecs
import random

#Eingehende Daten vom MitM
class researchClass:
    def __init__(self):
        self.inventions=None
        
    def insertValue(self,jsonData):
        for key,value in jsonData.items():
            setattr(self,key,value)
    
class units:
    def __init__(self):
        self.id=None
        self.tile=None
        
class citys:
    def __init__(self):
        self.id=None
        self.tile=None
        self.has_orders=None
        
    def insertValue(self,jsonData):
        for key,value in jsonData.items():
            setattr(self,key,value)
    
def randomResearch(inventions,inventionsChange):
    choices=[]
    if inventions!=inventionsChange:
        for i in range(len(inventions)):
            if inventions[i]=='1':
                choices.append(i)
        choice=None
        if choices:
            choice=random.choice(choices)
        
        return choice   
    else:
        return None

def randomCityAction(cities,inventions,improvementList):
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
                    possibilites.append([n,city.get("id"),"building"])
        if possibilites:
            choice=random.choice(possibilites)
            choices.append(choice)
    return choices

def unitMove(units):
    choices=[]
  
    for unit in units:
        print(unit.get("type"))
        if unit.get("type")==None:
            buildCity=random.randint(1,10)
            if buildCity==10:
                choices.append({"kind":"actionUnit","value":unit.get("id")})

        else:
            choiceDirection={"up","upRight","downRight","down","leftDown","leftUp"}
            choices.append({"kind":"moveUnit","value":[unit.get("id"),str(random.choice(list(choiceDirection)))]})
    
    return choices
            
def outputRequest(SocketMITM,queueActions):
    validJson=json.JSONDecoder()
    encryption=codecs.getincrementaldecoder("utf-8")()
    
    # buffer für unvollständige Pakete für große Grüße
    buffer=""
    changedData=None
    research=researchClass()
    cities=None
    inventionsChange=None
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
                #research choice (each round random)
                researchData=jsonData.get("research")
                research.insertValue(researchData)
                message=[]
                chooseResearch=randomResearch(research.inventions,inventionsChange)
                if chooseResearch!=None:
                    message.append({"kind":"research","value":chooseResearch})
                inventionsChange=research.inventions
                
                
                #random city action
                improvementList=jsonData.get("improvements")
                cities=jsonData.get("cities")
                cityActions=randomCityAction(cities,research.inventions,improvementList)
                for i in cityActions:
                    #print(json.dumps({"kind":"cityBuild","value":i}))
                    message.append({"kind":"cityBuild","value":i})
                
                #random unit moves    
                units=jsonData.get("units")
                unitActions=unitMove(units)
                for unitAction in unitActions:
                    message.append(unitAction)

                #end move
               # print({"kind":"endTurn","value":"demo"})
                message.append({"kind":"endTurn","value":"demo"})
                #print(message)
                queueActions.put(message)
                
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
    