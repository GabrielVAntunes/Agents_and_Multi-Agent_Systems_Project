import spade
import sys

from Agents.Manager import Manager
from Agents.Attraction import Attraction
from Agents.Visitor import Visitor
from Agents.Restaurant import Restaurant

from Classes.Coordinates import Coordinates

import time
import json

DOMAIN = "gabriel-hp"
PWORD = "NOPASSWORD"

async def main(option, target):

    try:
        with open("ParkLayout.json", "r", encoding="utf-8") as file:
            parkLayout = json.load(file)

    except FileNotFoundError:
        print(">> Error: File not found")
    except json.JSONDecodeError:
        print(">> Error: Invalid format")

    manager = Manager("manager@" + DOMAIN, PWORD, parkLayout["eventLocations"], option, target)
    await manager.start(auto_register = True)

    attractions = await attractionSetup(parkLayout["attraction"], option, target)
    time.sleep(0.2)
    print()
    
    restaurants = await restaurantSetup(parkLayout["restaurant"], option, target)
    time.sleep(0.2)
    print()

    visitors = await visitorSetup(100, parkLayout, option, target)
    time.sleep(0.2)
    print()


    await spade.wait_until_finished(manager)
    await manager.stop()
    
    return

async def attractionSetup(attLayout, option, target):
    attractions = [15]
    j = 1
    for z in range(1,6):
        for _ in range(3):

            i = str(j)
            attraction = Attraction(f"attraction_N{i}-Z{z}@" + DOMAIN, PWORD, f"@attraction_N{i}-Z{z}","manager@" + DOMAIN,
                                             Coordinates(attLayout[i]["xPosition"], attLayout[i]["yPosition"]),
                                             attLayout[i]["ageRestriction"], attLayout[i]["accessability"],
                                             attLayout[i]["adrenalineLevel"], attLayout[i]["minHeight"],
                                             attLayout[i]["capacity"], attLayout[i]["duration"],
                                             attLayout[i]["price"], z, j, option, target)
            
            await attraction.start()
            attractions.append(attraction)
            time.sleep(0.1)
            j+=1
    
    return attractions

async def restaurantSetup(restLayout, option, target):
    restaurants = [3]
    for j in range(1, 4):
        i = str(j)
        restaurant = Restaurant(f"restaurant_N{i}@" + DOMAIN, PWORD, f"@restaurant_N{i}", "manager@" + DOMAIN,
                                      Coordinates(restLayout[i]["xPosition"], restLayout[i]["yPosition"]),
                                      restLayout[i]["veganFriendly"], restLayout[i]["price"], j, option, target)
        await restaurant.start()
        restaurants.append(restaurant)
        time.sleep(0.1)
    
    return restaurants

async def visitorSetup(numVisitors, parkLayout, option, target):
    visitors = [numVisitors]
    i = 1
    while i <= numVisitors:
        for _ in range(25):
            if i > numVisitors:
                break
            visitor = Visitor(f"Visitor_N{i}@" + DOMAIN, PWORD, f"@visitor_N{i}", "manager@" + DOMAIN, parkLayout["entrances"], i, option, target)
            await visitor.start()
            visitors.append(visitor)
            time.sleep(0.1)
            i+=1
        time.sleep(3)
    return visitors

if __name__ == "__main__":
    # Verifica se os argumentos foram passados (ex: python script.py user@server pass)
    if len(sys.argv) == 1:
        option = 0

    elif len(sys.argv) == 3:
        
        if (sys.argv[1] == "-p"):

            perspective = sys.argv[2]

            match perspective:
                case "v":
                    option = 1
                case "a":
                    option = 2
                case "r":
                    option = 3
                case "m":
                    option = 4

            spade.run(main(option, 0))
        else:
            print("input must be in the following format: \"python main.py -p <perspective>\"")

    elif len(sys.argv) == 5:

        if (sys.argv[1] == "-p" and sys.argv[2] == "v" and sys.argv[3] == "-t"):

            perspective = sys.argv[2]

            option = 1
            target = sys.argv[4]

            spade.run(main(int(option), int(target)))
        else:
            print("input must be in the following format: \"python main.py -p v -t <target>\"")
    
    spade.run(main(0, 0))