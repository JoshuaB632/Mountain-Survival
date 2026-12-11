movement = {"go", "move", "head", "travel", "bear", "proceed", "continue", "push", "run", "walk", "dash", "rush", "sprint", "bolt", "stroll", "march", "trek", "follow"}
default_move = "go"
direction = {"north", "east", "south", "west", "northeast", "southeast", "southwest", "northwest", "left", "right", "forward", "backward", "ahead", "behind", "back", "sail"}
key_directions = ["north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest", "sail"]

keywords = set.union(movement, direction)

chars_to_remove = ".,?!@#$%^&*()'\";:<>-_=+{}[]\\|"

debug = False

#extra keywords is for room specific items (ex: lantern for a room with a lantern inside)
def read_input(extra_keywords = {}):
    #get user input and clean it
    user_input = input("Input your action: ").strip().lower()
    for c in chars_to_remove:
        user_input = user_input.replace(c, "")

    if debug:
        print("Formatting input:", user_input)

    #remove every word that's not a keyword
    keyword_input = []
    for word in user_input.split():
        if word in keywords:
            keyword_input.append(word)

    if debug:
        user_input = " ".join(keyword_input)
        print("Keyword input:", user_input)

    #clean keywords further and combine relevant ones (will be replaced with just calling methods I think)
    user_input = ""
    action_list = []
    while len(keyword_input) > 0:
        word = keyword_input[0]
        if word in movement:
            if len(keyword_input) > 1 and keyword_input[1] in direction:
                keyword_input.pop(0) #get rid of movement, replace with default movement word
                action_list.append(default_move + " " + keyword_input.pop(0))
            else:
                keyword_input.pop(0)
        elif word in direction:
            #eventually, might want to add checks if previous movement action was meant to include this (ex: move up and left)
            keyword_input.pop(0)
        else:
            keyword_input.pop(0)

    if debug:
        user_input = ";".join(action_list)
        print("List of actions:", user_input)

    return action_list

def get_direction(input_dir, facing, valid_directions):
    if input_dir in key_directions:
        if key_directions.index(input_dir) in valid_directions:
            return key_directions.index(input_dir)
    else:
        if input_dir == "left":
            index_list = [7, 6, 5]
        elif input_dir == "right":
            index_list = [1, 2, 3]
        elif input_dir == "forward" or input_dir == "ahead":
            index_list = [0]
        elif input_dir in ["backward", "behind", "back"]:
            index_list = [4]
        else:
            index_list = []
        for x in index_list:
            if (x + facing) % 8 in valid_directions:
                return (x + facing) % 8
    return None



class Room():
            #inputs: str, str, int (0-9 corresponding to key_directions), dict
    def __init__(self, room_name, room_description = "", room_direction = 0, room_connections = dict(), extra_keywords = {}):
        self.name = room_name
        self.desc = room_description
        self.dir = room_direction
        self.conn = room_connections
        self.extr = extra_keywords
    def set_description(self, room_description):
        self.desc = room_description
    def set_direction(self, room_direction):
        self.dir = room_direction
    def set_connections(self, room_connections):
        self.conn = room_connections
    def set_extra_keywords(self, extra_keywords):
        self.extr = extra_keywords
    def add_connections(self, room_connections):
        self.conn = self.conn | room_connections
    def play(self, action_list = None):
        #if there aren't any actions, play the room normally
        if action_list == None:
            print(self.name, end="\n\n")
            print(self.desc)
            action_list = read_input(self.dir)
        #action list should exist now
        #if action list is empty, invalid command
        if len(action_list) == 0:
            print("Sorry, that action wasn't recognized. Try again.\n")
        #action list isn't empty
        else:
            current_action = action_list[0]
            #print(current_action)
            #if move action
            if (default_move + " ") in current_action:
                move_direction = current_action[current_action.find(" ")+1:]
                move_direction = get_direction(move_direction, self.dir, self.conn.keys())
                if move_direction == None:
                    print("Sorry, you can't move that way.\n")
                else:
                    Room.play(self.conn[move_direction], None if len(action_list) <= 1 else action_list[1:])

        print()
        self.play(None if len(action_list) <= 1 else action_list[1:])



def main():
    room_list = [Room("Start", "The sun begins to set between the dual mountain peaks across the lake to the West. To the Southwest is a Gravel Trail heading uphill and to the Northwest is a small Stream.", {"gravel": 5, "trail": 5, "uphill": 5, "stream":7}),
                 Room("Stream", "A small stream of water flows out from the lake across the grassy landscape, flowing away from the lake, towards the Northeast. In that same direction, the distant sound of a Small Waterfall can be heard, to the Northwest is a trail leading into the Forest, and to the Southeast is the Start where you began.", {"stream":1, "waterfall":1, "trail":7, "forest":7, "start":3}),        #1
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
    room_list[0].play()

if __name__ == "__main__":
    main()


































