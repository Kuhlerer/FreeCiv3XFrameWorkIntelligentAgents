# https://docs.python.org/3/howto/sockets.html für die Seite Programm <--> Server(FreeCiv)
# FreeCiv spezifischer Code an den FreeCiv Code angepasst
# https://eecs485staff.github.io/p4-mapreduce/threads-sockets.html für threading
import socket
import json
import threading
import queue
import random
import string
from pathlib import Path # rein debugging

"""_summary_: We define classes based on the objects we want to store and populate their attributes. Each class has an 
insertValue function that fills in data from packets received from the Freeciv server. 
We use this approach instead of relying on the fields array, which proved inconsistent in some of my tests.
"""
class playerClass:
    def __init__(self):
        self.playerno=None 
        self.name=None 
        self.username=None 
        self.unassigned_user=None 
        
        self.score=None 
        self.is_male=None 
        self.was_created=None 
        self.government=None 
        self.target_government=None 
        self.real_embassy=None 
        self.mood= None 
        self.style=None 
        self.music_style=None 
        self.nation=None 
        self.team=None 
        self.is_ready=None 
        self.phase_done=None 
        self.nturns_idle=None 
        self.turns_alive=None 
        self.is_alive=None 
        
        self.autoselect_weight=None
        
        self.gold=None
        self.tax=None
        self.science=None
        self.luxury=None
        self.infrapoints=None
        
        self.tech_upkeep_16=None
        self.tech_upkeep_32=None
        self.science_cost=None
        
        self.is_connected=None
        self.revolution_finishes=None
        self.ai_skill_level=None
        self.barbarian_type=None
        self.gives_shared_vision=None
        self.gives_shared_tiles=None
        self.history=None
        self.culture=None
        self.love=None
        
        self.color_valid=None
        self.color_changeable=None
        self.color_red=None
        self.color_green=None
        self.color_blue=None
        
        self.BV_PLR_FLAGS=None
        
        self.wonders=None
        
        self.multip_count=None
        self.multiplier=None
        self.multiplier_target=None
        self.multiplier_changed=None
    
    def insertValue(self,jsonData):
        if jsonData.get("name")=="Tobi":
            for key,value in jsonData.items():
                setattr(self,key,value)
    
        
    def getName(self):
        return self.name
        
class researchClass:
    def __init__(self):
        self.techs_researched=None
        self.future_tech=None
        self.researching=None
        self.researching_cost=None
        self.bulbs_researched=None
        self.tech_goal=None
        self.total_bulbs_prod=None
        self.inventions=None
    
    def insertValue(self,jsonData):
        for key,value in jsonData.items():
            setattr(self,key,value)
        
    def getInventions(self):
        return self.inventions
    
class unitClass:
    def __init__(self):
        self.id=None
        self.owner=None
        self.nationality=None
        self.tile=None
        self.facing=None
        self.homecity=None
        
        self.upkeep=None
        
        self.veteran=None
        self.ssa_controller=None
        self.paradropped=None
        self.occupied=None
        self.transported=None
        self.done_moving=None
        self.stay=None
        self.birth_turn=None
        self.current_form_turn=None
        
        self.type=None
        self.transported_by=None
        self.carrying=None
        self.movesleft=None
        self.hp=None
        self.fuel=None
        self.activity_count=None
        self.changed_from_count=None
        self.goto_tile=None
        self.activity=None
        self.activity_tgt=None
        self.changed_from=None
        self.changed_from_tgt=None
        
        self.battlegroup=None
        
        self.has_orders=None
        self.orders_length=None
        self.orders_index=None
        self.orders_repeat=None
        self.orders_vigilant=None
        self.orders=None
        
        self.action_decision_want=None
        self.action_decision_tile=None
        
        self.realx=None
        self.realy=None
        
    def insertValue(self,jsonData):
        for key,value in jsonData.items():
            setattr(self,key,value)
        #print(vars(self))    
     
    #Wird verwendet um zu testen ob es sich um eine neue Unit handelt oder eine existierende bekannte ID
    def getId(self):
        return self.id
    
    def getTile(self):
            return self.tile
        
    #Rechnet die Koordinaten von Tile zu X und Y Position
    def setRealXY(self,mapInfo):
        self.realx=self.tile % mapInfo.getXsize()
        self.realy=self.tile // mapInfo.getXsize()
            
        
    def getRealXY(self):
        return self.realx,self.realy
    
    #Bestimmt basierend auf den X Y Koordinaten die umliegenden 6 Felder
    def getAddjacentTiles(self,mapInfo,tileList):
            odd=self.realy % 2
            xOffset=[] # Oben; Obenrechts; Untenrechts, Unten; Untenlinks; Obenlinks
            yOffset=[-2,-1,1,2,1,-1] # Oben; Obenrechts; Untenrechts; Unten; Untenlinks; Obenlinks
            if odd==1:
                xOffset=[0,1,1,0,0,0]
            else:
                xOffset=[0,0,0,0,-1,-1]
            
            possibleFields=[]
            for i in range(len(xOffset)):
                radjazentField=(self.realx+xOffset[i]) + ((self.realy+yOffset[i])*mapInfo.getXsize())
                possibleFields.append(radjazentField)
            return possibleFields
        
class cityClass:
    def __init__(self):
        self.id=None
        self.tile=None
        
        self.owner=None
        self.original=None
        self.size=None
        self.city_radius_sq=None
        self.style=None
        self.capital=None
        
        self.ppl_happy=None
        self.ppl_content=None
        self.ppl_unhappy=None
        self.ppl_angry=None
        
        self.specialists_size=None
        self.specialists=None
        
        self.history=None
        self.culture=None
        self.buy_cost=None
        
        self.surplus=None
        self.waste=None
        self.unhappy_penalty=None
        self.prod=None
        self.citizen_base=None
        self.usage=None
        self.food_stock=None
        self.shield_stock=None
        
        self.trade_route_count=None
        
        self.pollution=None
        self.illnes_trade=None
        self.production_kind=None
        self.production_value=None
        
        self.turn_founded=None
        self.turn_last_built=None
        self.changed_from_kind=None
        self.changed_from_value=None
        self.before_change_shields=None
        self.disbanded_shields=None
        self.caravan_shields=None
        self.last_turns_shield_surplus=None
        
        self.airlift=None
        self.did_buy=None
        self.did_sell=None
        self.was_happy=None
        
        self.anarchy=None
        self.rapture=None
        
        self.diplomat_investigate=None
        self.walls=None
        self.city_image=None
        
        self.steal=None
        
        self.worklist=None
        
        self.improvements=None
        self.city_options=None
        self.wl_cb=None
        self.aquire_type=None
        self.name=None
        
        
        self.possibilities=None
        self.isReady=True
    
    def insertValue(self,jsonData):
            for key,value in jsonData.items():
                setattr(self,key,value)
    
    def getId(self):
        return self.id
    
class rulesetBuildingClass:
    def __init__(self):
        self.id=None
        self.genus=None
        self.name=None
        self.rule_name=None
        self.graphic_str=None
        self.graphic_alt=None
        self.graphic_alt2=None
        self.reqs_count=None
        self.reqs=None
        self.obs_count=None
        self.obs_reqs=None
        self.build_cost=None
        self.upkeep=None
        self.sabotage=None
        self.flags=None
        self.soundtag=None
        self.soundtag_alt=None
        self.soundtag_alt2=None
        self.helptext=None
    
    #Requirements des Gebäude checken um zu testen ob man es bauen darf
    def getReqs(self):
        return self.reqs
    
    def insertValue(self,jsonData):
        for key,value in jsonData.items():
            setattr(self,key,value)
        
    def getId(self):
        return self.id
    
    def getHelptext(self):
        return self.helptext    
    
    def getName(self):
        return self.name
    
    def setIdZero(self):
        self.id=0
    
class rulesetUnitClass:
    def __init__(self):
        self.id=None
        self.name=None
        self.rule_name=None
        self.graphic_str=None
        self.graphic_alt=None
        self.graphic_alt2=None
        self.sound_move=None
        self.sound_move_alt=None
        self.sound_fight=None
        self.sound_fight_alt=None
        self.unit_class_id=None
        self.build_cost=None
        self.pop_cost=None
        self.attack_strength=None
        self.defense_strength=None
        self.move_rate=None
        self.build_reqs_count=None
        self.build_reqs=None
        self.vision_radius_sq=None
        self.transport_capacity=None
        self.hp=None
        self.firepower=None
        self.obsoleted_by=None
        self.converted_to=None
        self.convert_time=None
        self.fuel=None

        self.happy_cost=None   # unhappy people in home city
        self.upkeep=None # normal upkeep cost (food, gold, shields)

        self.paratroopers_range=None # max range of paratroopers, ACTION_PARADROP*

        self.veteran_levels=None
        self.veteran_name=None
        self.power_fact=None
        self.move_bonus=None
        self.base_raise_chance=None
        self.work_raise_chance=None

        self.bombard_rate=None
        self.city_size=None
        self.city_slots=None

        self.tp_defense=None

        self.cargo=None
        self.targets=None
        self.embarks=None
        self.disembarks=None

        self.vlayer=None

        self.helptext=None

        self.flags=None
        self.roles=None

        self.worker=None
        
    def insertValue(self,jsonData):
        for key,value in jsonData.items():
            setattr(self,key,value)
        
    def getID(self):
        return self.id
    
class extrasClass:
    def __init__(self):
        self.id=None 
        self.name=None 
        self.rule_name=None 
        self.category=None 
        self.causes=None 
        self.rmcauses=None 
        self.activity_gfx=None 
        self.act_gfx_alt=None 
        self.act_gfx_alt2=None 
        self.rmact_gfx=None 
        self.rmact_gfx_alt=None 
        self.rmact_gfx_alt2=None 
        self.graphic_str=None 
        self.graphic_alt=None 
        self.reqs_count=None 
        self.reqs=None 
        self.rmreqs_count=None 
        self.rmreqs=None 
        self.appearance_chance=None 
        self.appearance_reqs_count=None 
        self.appearance_reqs=None 
        self.disappearance_chance=None 
        self.disappearance_reqs_count=None 
        self.disappearance_reqs=None 
        self.visibility_req=None 
        self.buildable=None 
        self.generated=None 
        self.build_time=None 
        self.build_time_factor=None 
        self.removal_time=None 
        self.removal_time_factor=None 
        self.infracost=None 
        self.defense_bonus=None 
        self.eus=None 
        self.native_to=None 
        self.flags=None 
        self.hidden_by=None 
        self.bridged_over=None 
        self.conflicts=None 
        self.no_aggr_near_city=None 
        self.helptext=None   
        
    def insertValue(self,jsonData):
        for key,value in jsonData.items():
            setattr(self,key,value)
            
    def getName(self):
        return self.name

class tileInfoClass:
    def __init__(self):
        self.tile=None
        
        self.continent=None
        self.known=None
        self.owner=None
        self.extras_owner=None
        self.worked=None
        
        self.terrain=None
        self.resource=None
        self.extras=None
        self.placing=None
        self.place_turn=None
        self.spec_sprite=None
        self.label=None
        
    def insertValue(self,jsonData):
        for key,value in jsonData.items():
            setattr(self,key,value)

    
    
    def getTile(self):
        return self.tile
    
    def getTerrain(self):
        return self.terrain
        
    def getExtras(self):
        return self.extras
           
class mapInfoClass:
    def __init__(self):
        self.xsize=None
        self.ysize=None
        self.topology_id=None
        self.wrap_id=None
        self.north_latitude=None
        self.south_latitude=None
                    
    def insertValue(self,jsonData):
        for key,value in jsonData.items():
            setattr(self,key,value)
            
    def getXsize(self):
        return self.xsize
    
    def getYsize(self):
            return self.ysize
 
class yearTurnClass:
    def __init__(self):
        self.year=None
        self.fragments=None
        self.turn=None
    
    def insertValue(self,jsonData):
        for key,value in jsonData.items():
            setattr(self,key,value)
    
class rulesetTech:
    def __init__(self):
        self.id=None
        self.root_req=None
        self.research_reqs_count=None
        self.research_reqs=None
        self.tclass=None
        self.removed=None
        self.flags=None
        self.cost=None
        self.num_reqs=None
        self.name=None
        self.rule_name=None
        self.helptext=None
        self.graphic_str=None
        self.graphic_alt=None       
    
    def insertValue(self,jsonData):
        for key,value in jsonData.items():
            setattr(self,key,value)
            
            
            
"""_summary_: This class sends data about the current game to our agent. It defines the contents of the message and how they are structured.

It represents the game’s key objects in a JSON-readable format that the agent can use to make decisions. 
The getData function combines all the data into a single JSON object and sends it to the agent.
"""
class gameInformationClass:
    def __init__(self):
        self.buffer=bytearray
        self.player=playerClass()
        self.research=researchClass()
        self.cityList=list()
        self.cityEnemyList=list()
        self.unitList=list()
        self.unitDict={}
        self.unitEnemyList=list()
        self.mapInfo=mapInfoClass()
        self.improvementList=[]
        self.unitRulesetList=[]
        self.extraList=[None]*38
        self.tileList=list()
        self.tileDict={}
        self.rulesetInventions=[None]*88
        self.yearTurnInfo=yearTurnClass()
        
    def getCities(self):
        if not self.cityList:
            return []
        else: 
            return [vars(city) for city in self.cityList]
    
    def getUnits(self):
        if not self.unitList:
            return []
        else: 
            return [vars(unit) for unit in self.unitList]
    
    def getEnemyCities(self):
        if not self.cityEnemyList:
            return []
        else: 
            return [vars(unit) for unit in self.cityEnemyList]
            
    def getEnemyUnits(self):
        if not self.unitEnemyList:
            return []
        else: 
            return [vars(unit) for unit in self.unitEnemyList]
            
    def getImprovements(self):
        return [vars(improvement) for improvement in self.improvementList]  
    
    def getUnitRuleset(self):
        return [vars(unitRule) for unitRule in self.unitRulesetList]
    
    def getExtraList(self):
        return [vars(extra) for extra in self.extraList]
    
    def getTechRuleset(self):
        return [vars(inventionsRule) for inventionsRule in self.rulesetInventions[1:]]
       
    def getData(self):
        output={"player":vars(self.player),"research":vars(self.research),"cities":self.getCities(),"enemyCities":self.getEnemyCities(),"units":self.getUnits(),"enemyUnits":self.getEnemyUnits(),"mapInfo":vars(self.mapInfo),"improvements":self.getImprovements(),"techRuleset":self.getTechRuleset()}
#,"unitRuleset":self.getUnitRuleset(),"extraList":self.getExtraList()
        jsonOutput=json.dumps(output)
        return jsonOutput
    

"""_summary_: This function builds valid Byte packets with JSON content from strings. It converts the assistants string commands into a format the Freeciv server can read.
   packet: contains the packet to translate
   return: packet with JSON content
"""
def buildJsonPackageOfString(packet):
    convertData= json.dumps(packet, separators=(",",":")).encode("utf-8")
    lengthData=len(convertData)+3 
    return lengthData.to_bytes(2,"big")+convertData+ b"\x00"

"""_summary_: This function converts byte packets containing JSON data, received from the Freeciv server, into valid JSON packets.
   packet: contains the packet to translate
   return: JSON packet
"""
def buildJsonPackageOfBytes(packet):
    lengthData=int.from_bytes(packet[:2],byteorder="big") #alles ab 2 byte einlesen
    stripData=packet[2:2+lengthData].rstrip(b"\x00") # Null byte am Ende abschneiden
    convertData=json.loads(stripData.decode("utf-8"))
    return convertData

"""_summary_: This function buffers packets because they may arrive incomplete. It yields each packet once it is complete.
   buffer: stores current not finished packets
   return: yields finished packets
"""
def bufferPackages(buffer: bytearray):
    while len(buffer) >= 2:
        whole_len = int.from_bytes(buffer[:2], "big")
        if whole_len < 2 or len(buffer) < whole_len:
            return  # Noch nicht das ganze Paket empfangen
        packet = bytes(buffer[:whole_len])
        del buffer[:whole_len]
        yield packet

"""_summary_:  The agent can use this function to select a research topic and build the JSON content for a Freeciv server packet.
   id: The ID of the technology being researched.
   return: packet with JSON content, choose technologie packet
"""
def sendResearch(id):
    paket = {'pid': 55, 'fields': [1], 'tech': int(id)}
    return buildJsonPackageOfString(paket)

"""_summary_:  The agent can use this function to select a building or unit for production in a city and generate the JSON content for a Freeciv server packet. 
Buildings and units are distinguished by their production kind, since they can share the same ID.
   id: ID of the unit or building
   cityid: The ID of the city producing the selected building or unit.
   category: building or unit, since IDs can be duplicated.
   return: packet with JSON content, choose unit or building
"""
def buildCity(id,cityid,category):
    if category=="building":
        productionKind=3
    elif category=="unit":
        productionKind=6
    paket= {'pid': 35, 'fields': [7],'city_id':cityid,'production_kind': productionKind ,'production_value': int(id)}
    #print(buildJsonPackageOfString(paket))
    return buildJsonPackageOfString(paket)

"""_summary_: This function can be used to move a unit. 
    The unit only needs to know which direction to move; the Freeciv server handles the rest. This function works only on hexagonal maps.
    id: The ID of the unit which should move
    direction: The direction in which the unit should go
    gameInformation: Provides the agent with the current location, so it doesn’t need to include that information itself.
    return: packet with JSON content to move unit
"""
def moveUnit(id,direction,gameInformation):
    unit=gameInformation.unitDict.get(id)
    targetDir=None
    #print(unit.id)
    match direction:
        case "up":
            targetDir=0
        case "upRight":
            targetDir=1
        case "downRight":
            targetDir=4
        case "down":
            targetDir=7
        case "leftDown":
            targetDir=6
        case "leftUp":
            targetDir=3
            
        case _:
            return 
    paket={'pid':73, 'fields':[103],'unit_id':id, 'src_tile':unit.tile,'length':1,'orders': [{'order': 3, 'activity': 16, 'target': -1, 'sub_target': -1, 'action': 125, 'dir': targetDir}],'dest_tile':unit.tile}
    #print(buildJsonPackageOfString(paket))
    return buildJsonPackageOfString(paket)

"""_summary_: At the moment, this function can only be used to found a city with a settler.
   id: Id of the unit on which the action should be used
   gameInformation: Is used to collect data about the unit, for example type
   return: packet with JSON content to build a city out of a settler
"""
def actionUnit(id,gameInformation):
    unit=gameInformation.unitDict.get(id)
    randomName = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
    if unit.type==None:
        paket={'pid':84,'fields':[27],'actor_id':id,'target_id':unit.tile,'name':randomName,'action_type':27}
        return buildJsonPackageOfString(paket)
    else:
        return None

"""_summary_: The agent can use this function to end its turn. It uses the current round to build the corresponding packet.
   gameInformation: Stores current round, which has to be included in end current turn
   return: packet with JSON content to end the current round.
"""
def endTurn(gameInformation):
    paket={'pid': 52, 'fields': [1], 'turn': gameInformation.yearTurnInfo.turn}
    return buildJsonPackageOfString(paket)


"""_summary_: In this thread, packets from the Freeciv server are read and processed. Objects are created or updated based on their packet IDs. 
This helps structure the data, add specific details to each type of data, and keep everything organized.
This function also triggers the next round.
    socketServer: Connection FreeCiv server
    connectionClient: Connection GUI Client, to update local client with new data
    askAgent: Queue with gamedata for agent decision
    gameInformation: Includes all game date relevant for the agents decision; send to the agent each round
"""
def serverToClientConnection(socketServer,connectionClient,askAgent,gameInformation):
    buffer=bytearray()
    try:
        while True:
            try:
                data = socketServer.recv(131072)
            except socket.timeout:
                print("Im Moment keine Daten")
                break
            
            buffer.extend(data)
            for packet in bufferPackages(buffer):
                    connectionClient.sendall(packet)
                    jsonData=buildJsonPackageOfBytes(packet)
                    match jsonData.get("pid"):
                        case 51: # alles mit player
                            gameInformation.player.insertValue(jsonData)
                            
                        #Alles mit research
                        case 60:
                            gameInformation.research.insertValue(jsonData)
                
                            
                        case 63: # alles mit UNSEREN units
                            units = next((a for a in gameInformation.unitList if a.getId()==jsonData.get("id")),None)
                            if units!=None:
                                units.insertValue(jsonData)
                                units.setRealXY(gameInformation.mapInfo)
                            else:
                                newUnit=unitClass()
                                newUnit.insertValue(jsonData)
                                gameInformation.unitList.append(newUnit)
                                gameInformation.unitDict[jsonData.get("id")]=newUnit
                                
                        case 64: # alles mit  NICHT UNSEREN units
                            units = next((a for a in gameInformation.unitEnemyList if a.getId()==jsonData.get("id")),None)
                            if units!=None:
                                units.insertValue(jsonData)
                            else:
                                newUnit=unitClass()
                                newUnit.insertValue(jsonData)
                                gameInformation.unitEnemyList.append(newUnit)
                                
                            
                        # unsere CITY PACKETS
                        case 31:
                            citys = next((a for a in gameInformation.cityList if a.getId() ==jsonData.get("id")),None)
                            #print(jsonData)
                            if citys !=None:
                                citys.insertValue(jsonData)
                            else:
                                city=cityClass()
                                city.insertValue(jsonData)
                                gameInformation.cityList.append(city)
                                #print(str(gameInformation.cityList)+ "test cityList")
                                
                        #Alle Informationen über andere Städte
                        case 32:
                            citys = next((a for a in gameInformation.cityEnemyList if a.getId() ==jsonData.get("id")),None)
                            if citys !=None:
                                citys.insertValue(jsonData)
                            else:
                                city=cityClass()
                                city.insertValue(jsonData)
                                gameInformation.cityEnemyList.append(city)    
                                  
                        #aktuell noch nicht verwendet
                        case 36:
                            y=1
                            
                        #ruleset inventions(research)
                        case 144:
                            inventionsRule=rulesetTech()
                            inventionsRule.insertValue(jsonData)
                            gameInformation.rulesetInventions[jsonData.get("id")]=inventionsRule
                            
                            
                            # ruleset buildings or improvements
                        case 150: 
                            #print(jsonData)
                            improvement=rulesetBuildingClass()
                            if jsonData.get("id")==None:
                                improvement.setIdZero()
                            improvement.insertValue(jsonData)
                            gameInformation.improvementList.append(improvement)     

                        #ruleset unit, wie viel hp usw.
                        case 140:
                            unitInfo=rulesetUnitClass()
                            unitInfo.insertValue(jsonData)
                            gameInformation.unitRulesetList.append(unitInfo)
                            
                        #Ping packets; wird vom sichtbaren Client aktuell synchronisiert
                        case 88|89:
                            y=1
                        
                        # Tile Packets
                        case 15:                          
                            if gameInformation.tileDict.get(jsonData.get("tile"))==None:
                                tile=tileInfoClass()
                                tile.insertValue(jsonData)
                                gameInformation.tileList.append(tile)
                                gameInformation.tileDict[jsonData.get("tile")]=tile
                            else:
                                tile=gameInformation.tileDict.get(jsonData.get("tile"))
                                tile.insertValue(jsonData)
                        
                            
                            #infos über extras (map) ressourcen etc
                        case 232:
                            extra=extrasClass()
                            extra.insertValue(jsonData) 
                            if (jsonData.get("id")==None):
                                gameInformation.extraList[0]=extra
                            else:
                                gameInformation.extraList[int(jsonData.get("id"))]=extra
                                
                                #map info; Kartengröße
                        case 17:
                            gameInformation.mapInfo.insertValue(jsonData)
                            

                        #new turn info
                        case 127:
                            gameInformation.yearTurnInfo.insertValue(jsonData)
                            
                        #Spiellogik; Einbindung externes System (new turn packet)
                        case 128:
                            askAgent.put(gameInformation)
                        case _:
                            x=1
    finally:
        socketServer.close()   
    
"""_summary_: This thread reads packets from the agent and, when possible, carries out the requested actions by building the 
    corresponding packets and sending them to the server. It uses the agent functions described above.
    socketAssistant: Accepts connections from agents, allowing different agents to connect to the game sequentially, but not simultaneously.
    handleSocks: A queue that stores the current connection for toAssistantThread.
    socketServer: Sends the agent’s decisions to the Freeciv server.
    gameInformation: Stores the current game state.
"""
def fromAssistantThread(socketAssistant,handleSocks,socketServer,gameInformation):
    while True:
        try:
            connectionAssistant, addressAssistant= socketAssistant.accept()
            handleSocks.put(connectionAssistant)
        except OSError as e:
            print("verbindungsfehler")
            break
        
        try:
            while True:
                try:
                    handleSocks.put(connectionAssistant)
                    answerAssistant=connectionAssistant.recv(131072)
                    request=json.loads(answerAssistant.decode('utf-8'))
                    for i in request:
                        kind=i.get("kind")
                        value=i.get("value")
                        match kind:
                            case "research":
                                socketServer.sendall(sendResearch(value))
                            case "cityBuild":
                                socketServer.sendall(buildCity(value[0],value[1],value[2]))
                            case "moveUnit":
                                socketServer.sendall(moveUnit(value[0],value[1],gameInformation))
                            case "actionUnit":
                                socketServer.sendall(actionUnit(value,gameInformation))
                            case "endTurn":
                                socketServer.sendall(endTurn(gameInformation))
                            case "raw":
                                socketServer.sendall(buildJsonPackageOfString(value))
                            
                            case _:
                                x=1
                except OSError:
                    break
        finally:
            connectionAssistant.close()
    
"""_summary_: This thread receives the start signal from ServerToClientConnection and sends the assistant a data package for the current round.
    It sends one each round to indicate that a new round has started.
    askAssistant: The currently connected agent.
    handleSocks: Stores the connection used to send all game data to the agent.
"""
def toAssistantThread(askAssistant,handleSocks):
    
    while True:
        request=askAssistant.get()
        try:
            if request is None:
                break
            while True:
                connection=handleSocks.get()
                try:
                    connection.sendall(request.getData().encode())
                    break
                except OSError:
                    connection.close()
                finally:
                    handleSocks.task_done()
        finally:
            askAssistant.task_done()
        
"""_summary_: Connects to the Freeciv server and the agent. It receives data from the GUI client and forwards it to the Freeciv server.
"""
    
    
#Queues für die Kommunikation zwischen Threads
askAssistant=queue.Queue()
handleSocks=queue.Queue()

#Um den Spielclient zu verbinden
socketClient=socket.socket(socket.AF_INET, socket.SOCK_STREAM) # Socket der mit dem Client Verbunden wird (aus Client Sicht Server)
socketClient.bind(('127.0.0.1',5556))
socketClient.listen()
connectionClient, addressClient = socketClient.accept()

bufferClient=bytearray()

#Um den Assistant zu verbinden
socketAssistant=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
socketAssistant.bind(('127.0.0.1',5555))
socketAssistant.listen()

gameInformation=gameInformationClass()

#Verbindung mit dem Server
daten = connectionClient.recv(131072)
socketServer=socket.create_connection(("127.0.0.1",6556),timeout=30) # Socket der mit dem FreeCiv Server verbunden wird (ist aber Client)
socketServer.sendall(daten)


#Startet die Server zum MitM Verbindung
threading.Thread(
    target=serverToClientConnection,
    args=(socketServer,connectionClient,askAssistant,gameInformation),
    daemon=True
).start()

#Startet die Assistant zum MitM Verbindung
threading.Thread(
    target=fromAssistantThread,
    args=(socketAssistant,handleSocks,socketServer,gameInformation),
    daemon=True
).start()

#Startet die MitM zum Assistant Verbindung
threading.Thread(
    target=toAssistantThread,
    args=(askAssistant,handleSocks),
    daemon=True
).start()

#Beinhaltet die MitM Client zum MitM Verbindung
while True:
    daten = connectionClient.recv(131072)
    bufferClient.extend(daten)
    if not daten:  # Client hat die Verbindung geschlossen
        break
    for packet in bufferPackages(bufferClient):
        jsonData=buildJsonPackageOfBytes(packet)
        match jsonData.get("pid"):
            case 60|66|55|56|73|74|82|83|84|85:
                #print(jsonData)
                y=1
            case 30|31|46|514|32|249|33|34|35|36|37|38|39|40|41|42|52:
                #print(jsonData)
                y=1
            case _:
                y=1
                
       
    socketServer.sendall(packet)
    