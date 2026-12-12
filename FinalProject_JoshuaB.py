#movement
movement = {"go", "move", "head", "travel", "bear", "proceed",
            "continue", "push", "run", "walk", "dash", "rush",
            "sprint", "bolt", "stroll", "march", "trek", "follow"}
default_move = "go"
#directions
direction = {"north", "east", "south", "west", "northeast", "southeast",
             "southwest", "northwest", "left", "right", "forward", "backward",
             "ahead", "behind", "back", "sail"}
key_directions = ["north", "northeast", "east", "southeast",
                  "south", "southwest", "west", "northwest", "sail"]
#extra
extras = {"exit", "quit"}

keywords = set.union(movement, direction, extras)

chars_to_remove = ".,?!@#$%^&*()'\";:<>-_=+{}[]\\|"

debug = False

#extra keywords is for room specific items (ex: lantern for a room with a lantern inside), direction_info is (facing, valid_dir, prev_dir)
def read_input(extra_keywords = {}, direction_info = None, user_input = None):
    #if no input, ask for input
    if user_input == None:
        #get user input and clean it
        user_input = input("Input your action: ").strip().lower()

    #quick formatting
    for c in chars_to_remove:
        user_input = user_input.replace(c, "")

    if debug:
        print("Formatted input:", user_input)

    #remove every word that's not a keyword until made a breaking action (like moving, which may require new context from new location to check keywords)
    if len(extra_keywords) == 0:
        keyword_set = keywords
    else:
        keyword_set = set.union(keywords, extra_keywords.keys())
    keyword_input = []
    remainder = ""
    break_action = False
    for i, word in enumerate(user_input.split()):
        if not break_action:
            #check if in keyword
            if word in keyword_set:
                keyword_input.append(word)
                #check break actions
                if (keyword_input[-1] in direction or (keyword_input[-1] in extra_keywords.keys() and type(extra_keywords[keyword_input[-1]]) == int)) and (keyword_input[-2] in movement):
                    break_action = True
        else:
            #add back to remainder
            remainder += word + " "

    if debug:
        user_input = " ".join(keyword_input)
        print("Keyword input:", user_input)
        print("Remaining to be processed:", remainder)

    #convert extra keywords to their specified value
    for i, word in enumerate(keyword_input):
        if word in extra_keywords.keys():
            keyword_input[i] = extra_keywords[word]

    #convert directions to indexes of key_directions
    for i, word in enumerate(keyword_input):
        if word in direction:
            keyword_input[i] = get_direction(word, direction_info[0], direction_info[1], direction_info[2])

    if debug:
        user_input = " ".join(map(str, keyword_input))
        print("Cleaned keyword input:", user_input)

    #clean keywords further and combine relevant ones (will be replaced with just calling methods I think)
    user_input = ""
    action_list = []
    while len(keyword_input) > 0:
        word = keyword_input[0]
        if word in movement:
            if len(keyword_input) > 1 and (type(keyword_input[1]) == int and 0 <= keyword_input[1] <= 7):
                keyword_input.pop(0) #get rid of movement, replace with default movement word
                action_list.append(default_move + " " + str(keyword_input.pop(0)))
            else:
                keyword_input.pop(0)
        elif type(word) == int:
            #eventually, might want to add checks if previous movement action was meant to include this (ex: move up and left)
            keyword_input.pop(0)
        elif word in extras:
            action_list.append(word)
            keyword_input.pop(0)
        else:
            keyword_input.pop(0)

    if debug:
        user_input = ";".join(action_list)
        print("List of actions:", user_input)

    return (action_list, None) if len(remainder) == 0 else (action_list, remainder)

def get_direction(input_dir, facing, valid_directions, prev_dir = None):
    if input_dir in key_directions:
        if key_directions.index(input_dir) in valid_directions:
            return key_directions.index(input_dir)
    else:
        if input_dir == "left":
            index_list = [7, 6, 5]
        elif input_dir == "right":
            index_list = [1, 2, 3]
        elif input_dir in ["forward", "ahead"]:
            index_list = [7, 0, 1]
        elif input_dir in ["backward", "behind"]:
            index_list = [3, 4, 5]
        elif input_dir == "back":
            if not prev_dir == None:
                index_list = [(prev_dir + x - facing) % 8 for x in [3, 4, 5]]
            else:
                index_list = [(facing + x) % 8 for x in [3, 4, 5]]
        else:
            index_list = []
        for x in index_list:
            if (x + facing) % 8 in valid_directions:
                return (x + facing) % 8
    return 9
    #NOTE: 9 is error return



class Room():
            #inputs: str, str, int (0-9 corresponding to key_directions), dict
    def __init__(self, room_name, room_description = "", room_connections = dict(), extra_keywords = {}):
        self.name = room_name
        self.desc = room_description
        self.conn = room_connections
        self.extr = extra_keywords
    def set_description(self, room_description):
        self.desc = room_description
    def set_connections(self, room_connections):
        self.conn = room_connections
    def set_extra_keywords(self, extra_keywords):
        self.extr = extra_keywords
    def add_connections(self, room_connections):
        self.conn = self.conn | room_connections
    def play(self, facing, user_input = None, prev_dir = None):
        #if there aren't any actions, play the room normally
        if user_input == None:
            print(self.name, end="\n\n")
            print(self.desc)
            user_input = read_input(self.extr, (facing, self.conn.keys(), prev_dir))
        #if there is user_input, one of two cases
        else:
            #if there are not same room actions, process rest of input
            if len(user_input[0]) == 0:
                user_input = read_input(self.extr, (facing, self.conn.keys(), prev_dir), user_input[1])
            #else there are same room actions, and just continue

        #user_input should exist now
        action_list = user_input[0]
        #if action list is empty, invalid command
        if len(action_list) == 0:
            print("Sorry, that action wasn't recognized. Try again.\n")

        #action list isn't empty
        else:
            current_action = action_list[0]

            #if an extras action
            if current_action in extras:
                #check if its exit command
                if current_action == "exit" or current_action == "quit":
                    return None

            #elif move action
            elif (default_move + " ") in current_action:
                #move_direction = current_action[current_action.find(" ")+1:]
                move_direction = int(current_action[-1])
                #move_direction = get_direction(move_direction, facing, self.conn.keys())
                if move_direction == 9:
                    print("Sorry, you can't move that way.\n")
                else:
                    print("Going to", self.conn[move_direction].name, end="\n\n")
                    Room.play(self.conn[move_direction], facing, None if user_input[1] == None else ([], user_input[1]), move_direction)
                    return None

        print()
        self.play(facing, None if len(action_list) <= 1 else (action_list[1:], user_input[1]), prev_dir)



def main():
    room_list = [Room("Start", "The sun begins to set between the dual mountain peaks across the lake to the West. To the Southwest is a Gravel Trail heading uphill and to the Northwest is a small Stream.", {}, {"gravel": 5, "trail": 5, "uphill": 5, "stream":7}),
                 Room("Stream", "A small stream of water flows out from the lake across the grassy landscape, flowing away from the lake, towards the Northeast. In that same direction, the distant sound of a Small Waterfall can be heard, to the Northwest is a trail leading into the Forest, and to the Southeast is the Start where you began.", {}, {"stream":1, "waterfall":1, "trail":7, "forest":7, "start":3}),        #1
                 Room("Gravel", ""),        #2
                 Room("Forest", ""),        #3
                 
                 Room("Small Waterfall"),   #4
                 Room("Forest Edge", ""),   #5
                 Room("Vista", ""),         #6
                 Room("Clearing", ""),      #7
                 
                 Room("Dock", ""),          #8
                 Room("Forest Maze", ""),   #9
                 Room("Campsite", ""),      #10
                 Room("Hidden Dock", ""),   #11
                 
                 Room("Cabin", ""),         #12
                 Room("Secret Trail", ""),  #13
                 Room("Island", "")]        #14

    room_list[0].set_connections({7:room_list[1], 5:room_list[2]})
    room_list[1].set_connections({7:room_list[3], 1:room_list[4], 3:room_list[0]})
    room_list[2].set_connections({0:room_list[0], 3:room_list[6], 5:room_list[5]})
    room_list[3].set_connections({6:room_list[8], 0:room_list[7], 2:room_list[1]})

    room_list[4].set_connections({5:room_list[1]})
    room_list[5].set_connections({1:room_list[2], 5:room_list[9]})
    room_list[6].set_connections({2:room_list[2]})
    room_list[7].set_connections({2:room_list[10], 4:room_list[3]})

    room_list[8].set_connections({2:room_list[3]}) #sailing will be handled separately
    room_list[9].set_connections({0:room_list[11], 2:room_list[5]})
    room_list[10].set_connections({2:room_list[13], 5:room_list[7]})
    room_list[11].set_connections({4:room_list[9]}) #sailing will be handled separately

    room_list[12].set_connections({2:room_list[9]})
    room_list[13].set_connections({7:room_list[10]})
    #14 has no connections, sailing will be handled separately
    
    print("Night is coming. Find proper shelter.\n\n")
    room_list[0].play(6) #input facing west to start
    print("Game over.")

if __name__ == "__main__":
    main()


































