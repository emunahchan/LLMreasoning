import random
import sys
import math


# Prescribed lists of names
person_names = ["Alice", "Bob", "Charlie", "Diana", "Ethan", "Fiona", "George", "Hannah", "Ivy", "James", "Ken", "Leon", "Mary", "Nancy", "Oscar", "Peter", "Queenie", "Rachel", "Samuel", "Tom", "Uno", "Victor", "William", "Xavier", "Yuki", "Zara"]
pet_names = ["anole", "bat", "cat", "dog", "eel", "fox", "goose", "hamster", "indyspitz", "jellyfish", "koi", "lion", "monkey", "nightingale", "otter", "parrot", "quail", "raccoon", "squirrel", "turtle", "umbrellabird", "vulture", "woodpecker", "xerus", "yak", "zebra"]

def assign_rooms(num_rooms, include_pets):
    if num_rooms > len(person_names):
        raise ValueError("Number of rooms exceeds available person names.")
    if include_pets and num_rooms > len(pet_names):
        raise ValueError("Number of rooms exceeds available pet names.")

    selected_persons = person_names[:num_rooms]
    shuffled_persons = random.sample(selected_persons, len(selected_persons))

    shuffled_pets = []
    if include_pets:
        selected_pets = pet_names[:num_rooms]
        shuffled_pets = random.sample(selected_pets, len(selected_pets))


#    print("Person and pet assignments to rooms:")
#    for i, name in enumerate(shuffled_persons, start=1):
#        if include_pets:
#           pet_name = shuffled_pets[i-1]
#           print(f"Room {i}: {name}, {pet_name}")
#        else:
#            print(f"Room {i}: {name}")

    return shuffled_persons, shuffled_pets

def generate_constraints(persons, pets):
    person_to_room = []
    pet_to_room = []
    occupancy = []
    pet_to_person = []
    adjacency = []
    ordering = []

    # (1) Person and pets to room mapping
    for i, person in enumerate(persons):
        room_status = ["o"] * len(persons)
        room_status[i] = "#"
        person_to_room.append(f"{person}: {' '.join(room_status)}")
       
    if pets:
       for i, pet in enumerate(pets):
           room_status = ["o"] * len(pets)
           room_status[i] = "#"
           pet_to_room.append(f"{pet}: {' '.join(room_status)}")

    occupancy = person_to_room + pet_to_room 

    # (2) Pet to person mapping
    if pets:
       for person, pet in zip(persons, pets):
           pet_to_person.append(f"{person} @ {pet}")

    # (3) Adjacency constraints
    for i in range(len(persons)):
        bit = random.randint(0, 1)
        if i < len(persons) - 1:
           if bit == 0:
              adjacency.append(f"{persons[i]} = {persons[i+1]}")
           else:
              adjacency.append(f"{persons[i+1]} = {persons[i]}")
               
        if pets:
           bit = random.randint(0, 1)
           if i < len(persons) - 1:
              if bit == 0:
                 adjacency.append(f"{persons[i]} = {pets[i+1]}")
                 adjacency.append(f"{pets[i]} = {persons[i+1]}")
                 adjacency.append(f"{pets[i]} = {pets[i+1]}")                
              else:
                 adjacency.append(f"{pets[i+1]} = {persons[i]}")
                 adjacency.append(f"{persons[i+1]} = {pets[i]}")
                 adjacency.append(f"{pets[i+1]} = {pets[i]}")                


    # (4) Ordering constraints
    for i in range(len(persons)):
        for j in range(i+1, len(persons)):
            ordering.append(f"{persons[i]} <> {persons[j]}")
            if pets:
               ordering.append(f"{persons[i]} <> {pets[j]}")
               ordering.append(f"{pets[i]} <> {persons[j]}")
               ordering.append(f"{pets[i]} <> {pets[j]}")


    return occupancy, pet_to_person, adjacency, ordering

def generate_negative_constraints(persons, pets):
    not_person_to_room = []
    not_pet_to_room = []
    not_occupancy = []
    not_pet_to_person = []
    not_adjacency = []

    # (1a) Not Person and pet to room mapping
    for i, person in enumerate(persons):
        for j in range(len(persons)):
            if j != i:
               room_status = ["o"] * len(persons)
               room_status[j] = "x"
               not_person_to_room.append(f"{person}: {' '.join(room_status)}")

    if pets:
       for i, pet in enumerate(pets):
           for j in range(len(pets)):
               if j != i:
                  room_status = ["o"] * len(pets)
                  room_status[j] = "x"
                  not_pet_to_room.append(f"{pet}: {' '.join(room_status)}")

    not_occupancy = not_person_to_room + not_pet_to_room

    # (2a) Not Pet to person mapping
    if pets:
       for i, person in enumerate(persons):
           for j, pet in enumerate(pets):
               if j != i:
                  not_pet_to_person.append(f"{person} !@ {pet}")

    # (3a) Not Adjacency constraints
    for i in range(len(persons)):
        for j in range(i+1, len(persons)):
            if j < i-1 or j > i+1:
               bit = random.randint(0, 1)
               if bit == 0:
                  not_adjacency.append(f"{persons[i]} != {persons[j]}")
               else:
                  not_adjacency.append(f"{persons[j]} != {persons[i]}")                   
               
        if pets:
           bit = random.randint(0, 1)
           for j in range(len(pets)):
               if j < i-1 or j > i+1:
                  if bit == 0:
                     not_adjacency.append(f"{persons[i]} != {pets[j]}")
                  else:
                     not_adjacency.append(f"{pets[j]} != {persons[i]}")

    if pets:
       for i in range(len(pets)):
           for j in range(i+1, len(pets)):
               if j < i-1 or j > i+1:
                  bit = random.randint(0, 1)
                  if bit == 0:
                     not_adjacency.append(f"{pets[i]} != {pets[j]}")
                  else:
                     not_adjacency.append(f"{pets[j]} != {pets[i]}")                   

    return not_occupancy, not_pet_to_person, not_adjacency


def output_test_case(num_rooms, include_pets, f):
    print("{", end="", file=f)

    persons, pets = assign_rooms(num_rooms, include_pets)
    occupancy, pet_to_person, adjacency, ordering = generate_constraints(persons, pets)
    not_occupancy, not_pet_to_person, not_adjacency = generate_negative_constraints(persons, pets)

    print("\"prompt\": \"You are given a logic test.  Are you ready?\\n\\n Definition:\\n  Given X, Y, Z are persons, define the following symbolic relationships:\\n  1. X: # o o means that there are 3 rooms, and Person X is assigned to the room marked by #. For this example, X is assigned to the 1st room of the 3 rooms. Similarly, Y: o # o means that Person Y is assigned to the 2nd room.\\n  2. X: x o o means that there are 3 rooms, and Person X can’t be assigned to the room marked by x. For this example, X cannot be assigned to the 1st room of the 3 rooms. Similarly, Y: o x o means that Person Y can’t be assigned to the 2nd room.\\n  3. X = Y means Person X’s room is next to Person Y’s room regardless of the order. That is, X’s room can be before or after Y’s room.\\n  4. X <> Y means Person X’s room is before Person Y’s room.  That is, X’s room number is lower than Y’s. They need not be adjacent.\\n  5. X @ Y means that X and Y are assigned to the same room.\\n  6. ! is the negation of the subsequent relationship operator.\\n  For example, X != Y means that Person X’s room is not next to Person Y’s room. Similarly, X !@ Y means that X, Y cannot be assigned to the same room.\\n\\n  Instructions:\\n In the following questions, you are asked to assign rooms to the persons and their pets according to the given restrictions.  You should fill in as many rooms as possible, and all persons and their pets should be assigned rooms.  No pet can stay alone in any room.  Each room can accommodate at most one person and one pet.\", ", end="", file=f)

    print("\"question\" : \"There are", num_rooms, "rooms, which are assigned to ", ", ".join(person_names[:num_rooms]), end="", file=f)
    if include_pets:
       print(" with pets: ", ", ".join(pet_names[:num_rooms]), end="", file=f)
    print(". You should fill as many rooms as possible. Here are the restrictions for the room assignment:\\n\\n ", end="", file=f)

    count = 0.0
    counter = 1
    weight1 = len(occupancy)
    weight1a = len(not_occupancy)
    weight2 = len(pet_to_person) + len(occupancy) / 2
    weight2a = len(not_pet_to_person) + len(occupancy) / 2
    weight3 = len(adjacency) + 1
    weight3a = len(not_adjacency) + 1
    weight4 = len(ordering)

    while count < 1.1:
        num = random.randint(1, 7)
        if num == 1:
            if len(occupancy) > 0:
                item = random.choice(occupancy)
                occupancy.remove(item)
                print(counter, ". ", end="", file=f)
                print(item, "\\n ", end="", file=f)
                count += 1/weight1
                counter += 1
        
        if num == 2:
            if include_pets and len(pet_to_person) > 0:
                item = random.choice(pet_to_person)
                pet_to_person.remove(item)
                print(counter, ". ", end="", file=f)
                print(item, "\\n ", end="", file=f)
                count += 1/weight2 
                counter += 1
        if num == 3:
            if len(adjacency) > 0:
                item = random.choice(adjacency)
                adjacency.remove(item)
                print(counter, ". ", end="", file=f)
                print(item, "\\n ", end="", file=f)
                count += 1/weight3 
                counter += 1
        
        if num == 4:
            if len(ordering) > 0:
                item = random.choice(ordering)
                ordering.remove(item)
                print(counter, ". ", end="", file=f)
                print(item, "\\n ", end="", file=f)
                count += 1/weight4
                counter += 1

        if num == 5:
            if len(not_occupancy) > 0:
                item = random.choice(not_occupancy)
                not_occupancy.remove(item)
                print(counter, ". ", end="", file=f)
                print(item, "\\n ", end="", file=f)
                count += 1/weight1a
                counter += 1

        if num == 6:
            if include_pets and len(not_pet_to_person) > 0:
                item = random.choice(not_pet_to_person)
                not_pet_to_person.remove(item)
                print(counter, ". ", end="", file=f)
                print(item, "\\n ", end="", file=f)
                count += 1/weight2a
                counter += 1

        if num == 7:
            if len(not_adjacency) > 0: 
                item = random.choice(not_adjacency)
                not_adjacency.remove(item)
                print(counter, ". ", end="", file=f)
                print(item, "\\n ", end="", file=f)
                count += 1/weight3a
                counter += 1

    print("\\n\\n What are the tenants in the rooms?\", ", end="", file=f)

    print("\"completion\" : \"", end="", file=f)
    for i, name in enumerate(persons, start=1):
        if include_pets:
            pet_name = pets[i-1]
            print(f"Room {i}: {name}, {pet_name}", end="", file=f)
        else:
            print(f"Room {i}: {name}", end="", file=f)
        if i < len(persons):
            print("\\n ", end="", file=f)
    print("\", ", end="", file=f)

    print("\"label\" : \"true\"}", end="", file=f)


# Example usage

max_room = int(input("Enter maximum number of rooms: "))
total = int(input("Enter total number of test cases: "))
counter = 0

with open("question_20rooms.json", "w", encoding="utf-8") as f:
    old_stdout = sys.stdout
    sys.stdout = f
    print("[", end="", file=f)

    for num_rooms in range(3, max_room):
        num_test_case = min(math.floor(math.factorial(num_rooms) * 0.8), 2500)

        for i in range(1, num_test_case):
            include_pets = random.choice(["yes", "no"])
            output_test_case(num_rooms, include_pets, f)
            counter += 1
            if num_rooms == max_room - 1 and i == num_test_case - 1:
                pass
            else:
                print(", ", end="", file=f)
    print("]", file=f)
    f.close()

sys.stdout = old_stdout   # restore console
print("Number of test cases generated = ", counter)
