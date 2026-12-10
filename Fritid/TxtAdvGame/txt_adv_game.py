import random
import pathlib
import pygame
import yaml
import math
from copy import deepcopy
from yaml import load, Loader

game_version = "0.1.25 (indev)"

#Loads data from txt_adv_data folder. Insert the name of the file, minus file extension. Returns content of file.
def data_loader(name_of_data_file, file_location):
    parent_path = pathlib.Path(__file__).parent.resolve()
    data_path = parent_path / file_location

    path_of_data = data_path / (name_of_data_file + ".yml")

    with open(path_of_data ,"r") as f:
        data = load(f, Loader=Loader)
    return data

def data_writer(name_of_data_file, file_location, data):
    parent_path = pathlib.Path(__file__).parent.resolve()
    data_path = parent_path / file_location

    path_of_data = data_path / (name_of_data_file + ".yml")

    with open(path_of_data ,"w") as f:
        yaml.dump(data,f)

allied_starting_value = {
    "player" : {
        "name" : "Hero",
        "age" : 16,
        "gold" : 15,

        "class" : "knight",
        
        "health" : 20,
        "max_health" : 20,
        "starting_max_health" : 20,

        "exp" : 0,
        "level" : 1,
        "exp_to_level_up" : 10, # (level*20) - 10 

        "power_modifier" : 0,

        "status_effects" : {},

        "play_time" : 0
    }
}

characters = {
    "allied" : {

    },
    "enemys" : {
        
    }
}
characters["allied"] = deepcopy(allied_starting_value)

#battle variables
exp_gain = 0
gold_gain = 0
turn = 0
turn_order = []
turn_in_turn_order = 0
battle_over = True


char_choice_class = ["knight","mage"]

area = "forest"
areas = ["home", "store", "forest", "elemental fields"]

#dataloads
char_class_stats = data_loader("char_class_stats","txt_adv_data")
enemys_in_area = data_loader("enemys_in_area","txt_adv_data")
enemy_stats = data_loader("enemy_stats","txt_adv_data")
move_stats = data_loader("move_stats","txt_adv_data")
raw_item_value = data_loader("raw_item_value","txt_adv_data")
crafting_recipes = data_loader("crafting_recipes","txt_adv_data")
#dataloads (buttons)
main_menu_buttons = data_loader("button_values","txt_adv_data")["main_menu_buttons"]
save_file_selector_buttons = data_loader("button_values","txt_adv_data")["save_file_selector_buttons"]
character_creation_buttons = data_loader("button_values","txt_adv_data")["character_creation_buttons"]
main_game_ui_buttons = data_loader("button_values","txt_adv_data")["main_game_ui_buttons"]
inventory_buttons = data_loader("button_values","txt_adv_data")["inventory_buttons"]


shop_items = [ #items in the shop
    raw_item_value["iron sword"],
    raw_item_value["flaming scroll"],
    raw_item_value["health potion"],
    raw_item_value["greater health potion"],
    raw_item_value["gold crown of doom"],
    raw_item_value["sleeping bag"]
]


inventory = [] #list of items in the players inventory
available_moves = [] #moves/attacks the player can use in combat
known_crafting_recipes = [] #recipes the player knows
text_list = [] #list of all the text in the text window

#a marker for where text is being written (for example, name selector)
place_writting_in = ""
#active buttons on screen
existing_buttons = {}
#The primary game state. e.g: "main_menu save_files" or "game"
primary_game_state = "main_menu"
#save_file game is currently running in
active_save_file = None

#pygame setup
pygame.init()
screen_x = 1280
screen_y = 720
screen = pygame.display.set_mode((screen_x, screen_y))
clock = pygame.time.Clock()
running = True

#"Game" functions / functions that are remade versions of base python functions to work with the game
#----------------------------
def game_input(info_text):
    global running

    pygame.key.start_text_input()
    game_inputing = True
    input_text = ""

    while game_inputing:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.TEXTINPUT:
                input_text = input_text + event.text
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    game_inputing = False
                if event.key == pygame.K_BACKSPACE:
                    if input_text != "":
                        input_text = input_text[: -1]
        update_visual(info_text + input_text)
        pygame.display.flip()
    pygame.key.stop_text_input()
    return input_text

def game_print(text):
    global text_list

    text_list.append(text)
    if text == "clear_text":
        text_list.clear()

    menu_hight = screen_y * 0.6
    menu_text_size = menu_hight / 25
    menu_length = screen_x * 0.3

    font = pygame.font.Font("freesansbold.ttf", int(menu_text_size))

    text_is_good_length_false = False
    if text_is_good_length_false == False:
        text_length = 0
        for i in text_list:
            text_length += 1
            i_text_size = pygame.font.Font.size(font,i)[0]
            if pygame.font.Font.size(font,i)[0] > menu_length:
                text_length += int(i_text_size / menu_length) + (i_text_size % menu_length > 0) - 1

        if text_length > 25:
            text_list.pop(0)
        else:
            text_is_good_length_false == True
#stat/other menus
#----------------------------
def update_visual(input_text=""):
    char_class = characters["allied"]["player"]["class"]

    #resets screen
    screen.fill("black")
    #menu visual
    if "main_menu" in primary_game_state:
        screen.fill("gray70")
        visual_text(f"txt_adv_game_version_{game_version}",0,0,24,"black")
        if "character_creation" in primary_game_state:
            visual_text(active_save_file,0,24,24,"black")
            #class info / flavor
            rect = pygame.rect.Rect(350, 100, 550, 550)
            pygame.draw.rect(screen, "black", rect)
            rect = pygame.rect.Rect(360, 110, 530, 530)
            pygame.draw.rect(screen, "white", rect)
            visual_text(f"Class info: {char_class}",360, 110, 24, "black")
            rect = pygame.rect.Rect(350, 134, 550, 10)
            pygame.draw.rect(screen, "black", rect)
            i_num = 0
            for i in char_class_stats[char_class]["info_text"]:
                visual_text(i,360, (144 + 25 * i_num), 24, "black")
                i_num += 1

            #class info / items
            rect = pygame.rect.Rect(350, 450, 550, 10)
            pygame.draw.rect(screen, "black", rect)
            visual_text("Starting equipment: V", 360, 460, 24, "black")
            rect = pygame.rect.Rect(350, 484, 550, 10)
            pygame.draw.rect(screen, "black", rect)
            i_num = 0
            for i in char_class_stats[char_class]["starting_gear"]:
                visual_text(i,360, (494 + 25 * i_num), 24, "black")
                i_num += 1

            #class info / stats
            rect = pygame.rect.Rect(950, 90, 200, 400)
            pygame.draw.rect(screen, "black", rect)
            rect = pygame.rect.Rect(960, 100, 180, 380)
            pygame.draw.rect(screen, "white", rect)        
            visual_text(f"{char_class}: stats ",960, 100, 24, "black")
            rect = pygame.rect.Rect(950, 124, 200, 10)
            pygame.draw.rect(screen, "black", rect)
            visual_text("Health: V", 960, 134, 24, "black")
            visual_text(str(char_class_stats[char_class]["health_multi"]), 960, 158, 24, "black")
            visual_text("Power: V", 960, 192, 24, "black")
            visual_text(str(char_class_stats[char_class]["power_multi"]), 960, 216, 24, "black")

    #game visual
    elif "game" in primary_game_state:
        if area == "forest":
            background_colour = "green"
        elif area == "elemental fields":
            background_colour = "purple"
        elif area == "store":
            background_colour = "orange"
        elif area == "home":
            background_colour = "yellow"
        else:
            background_colour = "black"

        #area name in corner
        text = f"Area: {area}"

        screen.fill(background_colour)
        #screen.blit(text, textRect)
        visual_text(text, 0, 0, 24, "Black")

        if "game" == primary_game_state:
            visual_text(str(input_text), screen_x * 0.2, screen_y * 0.7,24,"black")

            stat_menu()
            if battle_over == False:
                battle_stat_menu()

            text_menu()
        elif "map" in primary_game_state:
            rect = pygame.rect.Rect(50, 50, screen_x - 100, screen_y - 100)
            pygame.draw.rect(screen, "burlywood", rect)
            rect = pygame.rect.Rect(60, 60, screen_x - 120, screen_y - 120)
            pygame.draw.rect(screen, "burlywood1", rect)
        elif "inventory" in primary_game_state:
            rect = pygame.rect.Rect(50, 50, screen_x - 100, screen_y - 100)
            pygame.draw.rect(screen, "burlywood", rect)
            rect = pygame.rect.Rect(60, 60, screen_x - 120, screen_y - 120)
            pygame.draw.rect(screen, "burlywood1", rect)


    show_buttons()
    return

def visual_text(text : str, position_left : int, position_top : int, text_size, color):
    #leave text_size and/or color as None for defult size/color
    if text_size == None:
        text_size = 16
    if color == None:
        color = "black"

    font = pygame.font.Font("freesansbold.ttf", int(text_size))
    text = font.render(text, True, color)
    rect = text.get_rect()
    rect.left = position_left
    rect.top = position_top
    

    screen.blit(text,rect)

    return

def stat_menu():
    global screen
    
    health = int(characters["allied"]["player"]["health"])
    max_health = int(characters["allied"]["player"]["max_health"])
    exp = int(characters["allied"]["player"]["exp"])
    max_exp = int(characters["allied"]["player"]["exp_to_level_up"])
    exp_procent = exp / max_exp
    if exp_procent > 1:
        exp_procent = 1

    menu_start = screen_x * 0.2
    menu_length = screen_x * 0.6
    menu_hight = screen_y * 0.2
    menu_boarder = screen_x * 0.005
    menu_part_size = menu_hight * 0.25
    menu_hight -= menu_boarder * 4

    #statmanu background
    rect = pygame.rect.Rect(menu_start - menu_boarder, (screen_y - menu_hight - menu_boarder), menu_length + menu_boarder*2, menu_hight + menu_boarder*2)
    pygame.draw.rect(screen, "black", rect)

    rect = pygame.rect.Rect(menu_start, (screen_y - menu_hight), menu_length, menu_hight)
    pygame.draw.rect(screen, "gray", rect)
    
    #healthbar
    rect = pygame.rect.Rect(menu_start, (screen_y - menu_hight), menu_length, menu_part_size)
    pygame.draw.rect(screen, "brown", rect)

    rect = pygame.rect.Rect(menu_start, (screen_y - menu_hight), (menu_length) * health / max_health, menu_part_size)
    pygame.draw.rect(screen, "red", rect)

    rect = pygame.rect.Rect(menu_start, (screen_y - menu_hight + menu_part_size), menu_length, menu_boarder)
    pygame.draw.rect(screen, "black", rect)
    
    health_text = str(health) + "/" + str(max_health)
    visual_text(health_text, screen_x/2 - (len(health_text)/2 ), screen_y - menu_hight, menu_part_size, "black")

    #Player & class & gold
    visual_text(str(characters["allied"]["player"]["name"]), menu_start, (screen_y - menu_hight + menu_part_size + menu_boarder), menu_part_size, "black")

    rect = pygame.rect.Rect(menu_start + menu_length * 0.33, (screen_y - menu_hight + menu_part_size + menu_boarder)-1, menu_boarder, menu_part_size+2)
    pygame.draw.rect(screen, "black", rect)

    visual_text(str(characters["allied"]["player"]["class"]).capitalize(), menu_start + menu_length * 0.33 + menu_boarder, (screen_y - menu_hight + menu_part_size + menu_boarder), menu_part_size, "black")

    rect = pygame.rect.Rect(menu_start + menu_length * 0.66, (screen_y - menu_hight + menu_part_size + menu_boarder)-1, menu_boarder, menu_part_size+2)
    pygame.draw.rect(screen, "black", rect)

    visual_text("Gold: " + str(characters["allied"]["player"]["gold"]).capitalize(), menu_start + menu_length * 0.66 + menu_boarder, (screen_y - menu_hight + menu_part_size + menu_boarder), menu_part_size, "black")

    rect = pygame.rect.Rect(menu_start, (screen_y - menu_hight + menu_part_size*2 + menu_boarder), menu_length, menu_boarder + 1)
    pygame.draw.rect(screen, "black", rect)

    #Level & expbar
    rect = pygame.rect.Rect(menu_start, (screen_y - menu_hight + menu_part_size*2 + menu_boarder*2), menu_length, menu_part_size)
    pygame.draw.rect(screen, "blue", rect)

    rect = pygame.rect.Rect(menu_start, (screen_y - menu_hight + menu_part_size*2 + menu_boarder*2), menu_length * exp_procent, menu_part_size)
    pygame.draw.rect(screen, "aqua", rect)

    rect = pygame.rect.Rect(menu_start, (screen_y - menu_hight + menu_part_size*3 + menu_boarder*2), menu_length, menu_boarder + 1)
    pygame.draw.rect(screen, "black", rect)

    visual_text("Level: " + str(characters["allied"]["player"]["level"]).capitalize(), menu_start, (screen_y - menu_hight + menu_part_size*2 + menu_boarder*2), menu_part_size, "white")

def text_menu():
    global text_list
    menu_start = screen_x * 0.01
    menu_top = screen_x * 0.03
    menu_length = screen_x * 0.3
    menu_hight = screen_y * 0.6
    menu_boarder = screen_x * 0.005
    text_colours = ["white","gray70"]

    rect = pygame.rect.Rect(menu_start - menu_boarder, menu_top - menu_boarder, menu_length + menu_boarder*2, menu_hight + menu_boarder*2)
    pygame.draw.rect(screen, "black", rect)

    rect = pygame.rect.Rect(menu_start,menu_top,menu_length,menu_hight)
    pygame.draw.rect(screen, "gray25", rect)

    menu_text_size = menu_hight / 25
    font = pygame.font.Font("freesansbold.ttf", int(menu_text_size))

    text_is_good_length_false = False
    if text_is_good_length_false == False:
        text_length = 0
        for i in text_list:
            text_length += 1
            if pygame.font.Font.size(font,i)[0] > menu_length:
                text_length += 1
        if text_length > 25:
            text_list.pop(0)
        else:
            text_is_good_length_false == True



    i_num = 0
    text_colour = -1
    amount_of_text_colours = len(text_colours) - 1
    for i in text_list:
        text_colour += 1
        if text_colour > amount_of_text_colours:
            text_colour = 0

        split_i = i.split()
        while split_i != []:
            text_to_print = ""
            while pygame.font.Font.size(font,(text_to_print + split_i[0]))[0] <= menu_length:
                text_to_print += " " + split_i.pop(0)
                if split_i == []:
                    break
            visual_text(text_to_print,menu_start, menu_top + i_num * menu_text_size, menu_text_size, text_colours[text_colour])
            i_num +=1


    return

def battle_stat_menu():
    menu_top = screen_x * 0.03
    menu_length = screen_x * 0.3
    menu_hight = 32
    menu_start = screen_x - menu_length - screen_x * 0.01
    menu_boarder = screen_x * 0.005

    profile_pos = menu_boarder + menu_hight + menu_top




    #turn counter
    rect = pygame.rect.Rect(menu_start - menu_boarder, menu_top - menu_boarder, menu_length + menu_boarder*2, menu_hight + menu_boarder*2)
    pygame.draw.rect(screen, "black", rect)
    rect = pygame.rect.Rect(menu_start,menu_top,menu_length,menu_hight)
    pygame.draw.rect(screen, "gray25", rect)
    visual_text(("Turn: " + str(turn)),menu_start,menu_top,menu_hight,"white")

    for i in turn_order:
        if check_if_ally(i) == True:
            allegiance = "allied"
        else:
            allegiance = "enemys"

        char_name = characters[allegiance][i]["name"]
        char_lv = characters[allegiance][i]["level"]
        char_hp = characters[allegiance][i]["health"]
        char_max_hp = characters[allegiance][i]["max_health"]

        if turn_order[turn_in_turn_order] == i:
            name_colour = "white"
        else:
            name_colour = "gray64"

        if allegiance == "allied":
            allegiance_colour = "green"
        else:
            allegiance_colour = "red"

        #healthbar
        rect = pygame.rect.Rect(menu_start - menu_boarder, profile_pos, menu_length + menu_boarder*2, menu_hight + menu_boarder)
        pygame.draw.rect(screen, "black", rect)
        rect = pygame.rect.Rect(menu_start, profile_pos, menu_length, menu_hight)
        pygame.draw.rect(screen, "brown", rect)
        rect = pygame.rect.Rect(menu_start, profile_pos, (menu_length * (char_hp / char_max_hp)), menu_hight)
        pygame.draw.rect(screen, "red", rect)
        #ally indicator
        rect = pygame.rect.Rect(menu_start - menu_boarder, profile_pos, menu_boarder, menu_hight)
        pygame.draw.rect(screen, allegiance_colour, rect)

        #name & level indicator
        visual_text((char_name + f" LV {char_lv}"), menu_start, profile_pos, menu_hight, name_colour)

        profile_pos += menu_hight + menu_boarder - 1

        if characters[allegiance][i]["status_effects"] != {}:
            status_hight = 24

            for effect in characters[allegiance][i]["status_effects"]:
                rect = pygame.rect.Rect(menu_start - menu_boarder, profile_pos, menu_length + menu_boarder*2, status_hight + menu_boarder)
                pygame.draw.rect(screen, "black", rect)
                rect = pygame.rect.Rect(menu_start, profile_pos, menu_length, status_hight)
                pygame.draw.rect(screen, "gray25", rect)
                visual_text((str(effect) + " " + str(characters[allegiance][i]["status_effects"][effect]) + "x"),menu_start, profile_pos, status_hight, "white")
                profile_pos += status_hight
            profile_pos += menu_boarder - 1

def show_items_in_inventory(show_price):
    temp_inv = []
    temp_inv += inventory
    price = ""
    

    while temp_inv != []:
        item_amount = temp_inv.count(temp_inv[0])
        item_name = temp_inv[0]

        if show_price == True:
            price = ": With sell value of : " + str(raw_item_value[item_name]["value"] - 1) + " Gold"

        game_print(str(item_amount) + "x " + item_name + price)
        while item_name in temp_inv:
            temp_inv.remove(item_name)
    return

def availble_crafting_recipes():
    global known_crafting_recipes
    shown_recipes = []

    for i in known_crafting_recipes:
        recipe_requires = 0
        recipe_fulfilled = 0
        for ii in crafting_recipes[i]:
            recipe_requires += ii[1]
            if inventory.count(ii[0]) >= ii[1]:
                recipe_fulfilled += ii[1]
            else:
                recipe_fulfilled += inventory.count(ii[0])

        game_print(f"{i}: ({recipe_fulfilled}/{recipe_requires})")
        shown_recipes.append(i)

    return shown_recipes

def crafting_menu(item_to_craft):
    items_has = 0
    items_need = 0
    recipe = crafting_recipes[item_to_craft]
    stat_menu()
    game_print(item_to_craft)
    for i in recipe:
        amount_in_inv = inventory.count(i[0])

        items_need += 1
        game_print(f"{i[0]} ({amount_in_inv}/{i[1]})")

        if amount_in_inv >= i[1]:
            items_has += 1

    if items_has == items_need:
        if game_input("Craft (Y/N) ").lower() == "y":
            for i in recipe:
                for ii in range(i[1]):
                    inventory.remove(i[0])
            inventory.append(item_to_craft)
            game_print(f"Crafted {item_to_craft}")
    return

def show_buttons():
    for i in existing_buttons:
        start = existing_buttons[i]["start"]
        top = existing_buttons[i]["top"]
        width = existing_buttons[i]["width"]
        height = existing_buttons[i]["height"]
        colour = existing_buttons[i]["colour"]
        effect = existing_buttons[i]["effect"]
        effect_2 = existing_buttons[i]["effect_2"]

        text = existing_buttons[i]["text"]
        text_size = existing_buttons[i]["text_size"]
        text_colour = existing_buttons[i]["text_colour"]

        if effect == "selector" and effect_2 == "name" and place_writting_in == "name_selector":
            boarder_colour = "gray80"
        else:
            boarder_colour = "black"

        rect = pygame.rect.Rect(start - 10, top - 10, width + 20, height + 20)
        pygame.draw.rect(screen, boarder_colour, rect)
        rect = pygame.rect.Rect(start, top, width, height)
        pygame.draw.rect(screen, colour, rect)

        visual_text(text,start,top,text_size,text_colour)
        if effect == "start_save_file":
            rect = pygame.rect.Rect(start, (top + text_size), width, 10)
            pygame.draw.rect(screen, boarder_colour, rect)

            file_data = data_loader(i,"save_data")

            if file_data != None:
                player_data = file_data["allied_char"]["player"]
                player_name = player_data["name"]
                player_level = player_data["level"]
                player_class = player_data["class"]
                player_time = player_data["play_time"]
                player_time = int((player_time / 30 ) / 60)



                visual_text(player_name,start,(top + 5 + text_size),text_size,text_colour)
                visual_text(player_class + " - LV" + str(player_level), start,(top + 5 + text_size*2),text_size,text_colour)
                visual_text("T: "+ str(player_time)+ " min", start,(top + 5 + text_size*3),text_size,text_colour)

        elif effect == "selector":
            rect = pygame.rect.Rect(start, (top + text_size), width, 10)
            pygame.draw.rect(screen, boarder_colour, rect)
            if effect_2 == "class":
                visual_text(characters["allied"]["player"]["class"],start,(top + 10 + text_size),text_size,text_colour)
            if effect_2 == "name":
                visual_text(characters["allied"]["player"]["name"],start,(top + 10 + text_size),text_size,text_colour)
#----------------------------
def inventory_items_to_moves():
    global available_moves
    global inventory

    available_moves = ["punch"]
    for i in inventory:
        if raw_item_value[i]["move"] != "N/A":
            available_moves.append(raw_item_value[i]["move"])

def main_screen(chosen):
    global characters
    global available_moves



    available_moves = ["Punch"]
    
    leveld_up = False
    if characters["allied"]["player"]["exp"] >= characters["allied"]["player"]["exp_to_level_up"]:
        characters["allied"]["player"]["exp"] -= characters["allied"]["player"]["exp_to_level_up"]
        characters["allied"]["player"]["level"] += 1
        leveld_up = True
    characters["allied"]["player"]["exp_to_level_up"] = (characters["allied"]["player"]["level"]*20) - 10


    #Stat setter
    characters["allied"]["player"]["power_modifier"] = 1 + (characters["allied"]["player"]["level"] * char_class_stats[characters["allied"]["player"]["class"]]["power_multi"]) #temp int class, be float later when otehr stuff works
    characters["allied"]["player"]["max_health"] = characters["allied"]["player"]["starting_max_health"] + int((3 * (characters["allied"]["player"]["level"] - 1)) * char_class_stats[characters["allied"]["player"]["class"]]["health_multi"])

    if leveld_up == True:
        characters["allied"]["player"]["health"] = characters["allied"]["player"]["max_health"]


    #crafting recipes
    for i in crafting_recipes:
        recipe_requires = 0
        recipe_fulfilled = 0
        for ii in crafting_recipes[i]:
            recipe_requires += ii[1]
            if inventory.count(ii[0]) >= ii[1]:
                    recipe_fulfilled += ii[1]
            else:
                recipe_fulfilled += inventory.count(ii[0])

        if recipe_requires / 2 <= recipe_fulfilled:
            if i not in known_crafting_recipes:
                known_crafting_recipes.append(i)

    #gives moves (in combat) from items
    inventory_items_to_moves()

    stat_menu()


    if chosen.lower() in commands:
        commands[chosen.lower()]()
    else:
        if "Use Help if stuck" != text_list:
            game_print("clear_text")
            game_print("Use Help if stuck")


    return

def is_button_pressed():
    return_value = (False,False,False)
    mouse_x, mouse_y = pygame.mouse.get_pos()
    for i in existing_buttons:
        button = existing_buttons[i]
        if button["start"] <= mouse_x <= button["start"] + button["width"] and button["top"] <= mouse_y <= button["top"] + button["height"]:
            return_value = (button["effect"], button["effect_2"], i)          
    return return_value
#command menu choices
#----------------------------
def help():
    game_print("clear_text")
    game_print("Go to area - Goes to different area if possible")
    game_print("Inventory - See inventory")
    game_print("Craft - Create new items using other items")
    game_print("Stats - See additional stats")
    game_print("Clear - clear this window")
    game_print("Location specific stuff. V")
    if area == "store":
        game_print("  Shop - See what the store has")
        game_print("  Sell - Sell stuff from your inventory")
    if area in enemys_in_area.keys():
        game_print("  Battle - Starts a battle against a random enemy")
    if area == "home":
        game_print("  Sleep - Take a nap and heal to full HP")
    
    main_screen(game_input(""))

def check_inventory():
    game_print("clear_text")
    
    show_items_in_inventory(False)

    if game_input("Look closer at an item? (Y/N) ").lower() == "y":
        item_looked_closer_at = game_input("Item Name: ").lower()
        if item_looked_closer_at in inventory:
            game_print("Description: " + str(raw_item_value[item_looked_closer_at]["description"]))
            game_print("Move it gives: " + str(raw_item_value[item_looked_closer_at]["move"]))
        else:
            main_screen("")
    else:
        main_screen("")

def craft():
    game_print("clear_text")
    game_print("Available recipes. V")
    recipes = availble_crafting_recipes()
    if recipes == []:
        game_print("No available recipes, try again later")

    craft_item_input = game_input("recipe to look at: ")
    if craft_item_input in recipes:
        game_print("clear_text")
        crafting_menu(craft_item_input)
    return

def check_stats():
    game_print("clear_text")
    game_print("Power modifier: " + str(characters["allied"]["player"]["power_modifier"]))

def go_to_area():
    global area
    game_print("clear_text")
    game_print("Areas: " + str(areas))
    select = game_input("Select a area: ")
    if select.lower() in areas:
        area = select
        main_screen("")

def start_battle():
    game_print("clear_text")

    if area in enemys_in_area.keys():
        global characters
        global turn
        global battle_over
        global gold_gain
        global exp_gain

        characters["enemys"] = {}
        characters["allied"]["player"]["status_effects"] = {}
        gold_gain = 0
        exp_gain = 0

        dif_num = characters["allied"]["player"]["level"]

        turn = 0

        enemy_id = -1
        lowest_enemy_strength = min(enemys_in_area[area].keys())
        if lowest_enemy_strength > dif_num:
            game_print("you are not strong enough to fight here")
            main_screen(game_input(""))
        else:
            while dif_num >= lowest_enemy_strength:
                enemy_id += 1
                valid_power = False
                while valid_power == False:
                    power_of_enemy = random.choice(list(enemys_in_area[area].keys()))
                    if power_of_enemy <= dif_num:
                        dif_num -= power_of_enemy
                        valid_power = True

                enemy = random.choice(enemys_in_area[area][power_of_enemy])

                add_new_char_to_combat(enemy_id,enemy,random.randrange(power_of_enemy,power_of_enemy + 3),False)

                battle_over = False
            turn_handler()
    else:
        game_print("No enemys around")
        main_screen(game_input(""))

def shop():
    global inventory
    global characters
    game_print("clear_text")

    if area == "store":
        game_print("Items in the shop. V")
        i_num = 0
        for i in shop_items:
            i_num += 1
            game_print("ID: " + str(i_num) + " | " + str(i["name"]) + ": With cost of: " + str(i["value"]) + " Gold")
        buy_choice = game_input("Insert Item ID to buy: ")
        if buy_choice.isdigit():
            if int(buy_choice) <= i_num and int(buy_choice) > 0:
                if characters["allied"]["player"]["gold"] >= shop_items[int(buy_choice) - 1]["value"]:
                    characters["allied"]["player"]["gold"] -= shop_items[int(buy_choice) - 1]["value"]
                    game_print("Remaining Gold: " + str(characters["allied"]["player"]["gold"]))
                    game_print("Bought: " + shop_items[int(buy_choice) - 1]["name"])
                    inventory.append(shop_items[int(buy_choice) - 1]["name"])
                else:
                    game_print("Not enough Gold")
                game_input("")


    else:
        game_print("there is no store around")
        main_screen(game_input(""))
    main_screen("")

def sell():
    global inventory
    global characters
    game_print("clear_text")

    if area == "store":
        if inventory != []:
            show_items_in_inventory(True)

            sold_item_ID = game_input("Item to sell: ")
            if sold_item_ID in inventory:
                amount_to_sell = game_input("How many do you want to sell? ")
                if amount_to_sell.isdigit():
                    amount_to_sell = int(amount_to_sell)
                    if amount_to_sell <= 0:
                        return
                    elif amount_to_sell > inventory.count(sold_item_ID):
                        amount_to_sell = inventory.count(sold_item_ID)

                    sell_value = (raw_item_value[sold_item_ID]["value"] - 1) * amount_to_sell
    
                    game_print("Sold Item(s): " + sold_item_ID + " for " + str(sell_value) + " Gold")
                    characters["allied"]["player"]["gold"] += sell_value
                    game_print("Current Gold: " + str(characters["allied"]["player"]["gold"]))
                    for i in range(amount_to_sell):
                        inventory.remove(sold_item_ID)
                    game_input("")

                else:
                    return

                

        else:
            game_print("Nothing to sell...")
            game_input("Done?")
    else:
        game_print("Theres is no one here to sell to")
        game_input("")


    main_screen("")

def sleep():
    global characters
    game_print("clear_text")

    if area == "home":
        characters["allied"]["player"]["health"] = characters["allied"]["player"]["max_health"]
        game_print("You took a nice nap in your bed, and feel refreshed")
        game_input("")
        main_screen("")
    elif "sleeping bag" in inventory:
        characters["allied"]["player"]["health"] = characters["allied"]["player"]["max_health"]
        game_print("You took a nap in a potato bag(?), at least you feel refreshed")
        game_input("")
        main_screen("")
        
    else:
        game_print("No where to sleep around here")
        game_input("")
        main_screen("")

def clear_text():
    global text_list
    text_list.clear()

def cheat_item_give():
    global inventory

    inventory.append(game_input("Give item: ").lower())

def quit():
    global running
    running = False

def return_to_main_menu():
    global primary_game_state
    primary_game_state = "main_menu"
    return

def save_game():
    data_to_save = {
        "allied_char" : characters["allied"],
        "inventory" : inventory,
        "area" : area,
    }
    data_writer(active_save_file,"save_data",data_to_save)
    game_print(f"game saved to {active_save_file}")
    return
#----------------------------
commands = {
    "help" : help,
    "go to area" : go_to_area,
    "inventory" : check_inventory,
    "craft" : craft,
    "stats" : check_stats,
    "clear" : clear_text,
    #saves and leaving and stuff
    "quit" : quit,
    "main menu" : return_to_main_menu,
    "save" : save_game,
    #area specific
    "battle" : start_battle,
    "shop" : shop,
    "sell" : sell,
    "sleep" : sleep,
    #cheats
    "give" : cheat_item_give,
}
#Battle stuff
                        #char_id, the id that the new thing is going to have. make sure this is not wrong EVER fricks stuff up
def add_new_char_to_combat(char_id,char,level,is_ally):
        if is_ally == True:
            allegiance = "allied"
        else:
            allegiance = "enemys"
        
        characters[allegiance][char_id] = {}
        characters[allegiance][char_id]["name"] = char
        characters[allegiance][char_id]["level"] = level


        characters[allegiance][char_id]["max_health"] = int(enemy_stats[characters[allegiance][char_id]["name"]]["hp"]  + ((characters[allegiance][char_id]["level"] - 1) * enemy_stats[characters[allegiance][char_id]["name"]]["hp"] * 0.2))
        characters[allegiance][char_id]["health"] = characters[allegiance][char_id]["max_health"]
        characters[allegiance][char_id]["status_effects"] = {}

def turn_handler():
    global characters
    global turn_in_turn_order
    global turn_order
    global turn

    turn = 1

    turn_in_turn_order = 0

    while battle_over == False:

        turn_order = []
        for i in characters["allied"]:
            turn_order.append(i)
        for i in characters["enemys"]:
            turn_order.append(i)

        turn_char = turn_order[turn_in_turn_order]

        do_turn(turn_char,check_if_ally(turn_char))

        if turn_in_turn_order >= len(turn_order) - 1:
            turn_in_turn_order = 0
            turn += 1
        else:
            turn_in_turn_order += 1

    return    

def check_if_ally(char_to_check):
    if char_to_check in characters["allied"]:
        return True
    else:
        return False

def do_turn(char_doing_turn,is_ally):
    global battle_over
    global turn_in_turn_order
    global turn_order

    if is_ally == True:
        allegiance = "allied"
    else:
        allegiance = "enemys"

    do_status_effects(char_doing_turn,allegiance)

    if characters[allegiance][char_doing_turn]["health"] <= 0:
        character_died(allegiance,char_doing_turn)
        turn_in_turn_order -= 1
        turn_order.remove(char_doing_turn)
        return
    else:
        stat_menu()
        battle_stat_menu()

        if is_ally:
            if char_doing_turn == "player":
                move_type = select_move_type()
                if move_type == "run":
                    stat_menu()
                    battle_over = True
                    game_print("You ran")
                    return
            else:
                target_of_attack = random.choice(list(characters["enemys"].keys()))
                chosen_attack = random.choice(enemy_stats[characters["allied"][char_doing_turn]["name"]]["moves"])

                do_attack(char_doing_turn,target_of_attack,chosen_attack)
                
        else:
            target_of_attack = random.choice(list(characters["allied"].keys()))
            chosen_attack = random.choice(enemy_stats[characters["enemys"][char_doing_turn]["name"]]["moves"])

            do_attack(char_doing_turn,target_of_attack,chosen_attack)
        return

def do_status_effects(char,allegiance):
    global characters

    effects_to_remove = []
    text_to_print = []
    effects = False
    if characters[allegiance][char]["status_effects"] != {}:
        effects = True
        for i in characters[allegiance][char]["status_effects"]:
            status_amount = characters[allegiance][char]["status_effects"][i]
            damage_to_take = 0
            if i == "on fire":
                damage_to_take = int(3 + status_amount * 0.5)
            if i == "bleeding":
                damage_to_take = int(1 + ((0.04 + 0.01 * status_amount) * characters[allegiance][char]["max_health"]))

            characters[allegiance][char]["health"] -= damage_to_take
            characters[allegiance][char]["status_effects"][i] -= 1
            if characters[allegiance][char]["status_effects"][i] == 0:
                effects_to_remove.append(i)


            if damage_to_take > 0:
                text_to_print.append(characters[allegiance][char]["name"] + " took " + str(damage_to_take) + " damage from [" + i + "]")


    if effects == True:
        for i in effects_to_remove:
            characters[allegiance][char]["status_effects"].pop(i)
        stat_menu()
        battle_stat_menu()

        for i in text_to_print:
            game_print(i)
        if damage_to_take > 0:
            game_input("")

    return

def choose_attack():
    stat_menu()
    battle_stat_menu()
    game_print("clear_text")

    game_print("Input (Back) to go back to choices")
    game_print("Avaible Moves: " + str(available_moves))

    return choice_in_choose_attack()

def choice_in_choose_attack():
    while True:
        chosen_attack = game_input("Choose Move: ").lower()
        if chosen_attack in available_moves:
            return chosen_attack
        elif chosen_attack == "back":
            return "back"
        else:
            game_print("Invalid")

def choose_attack_target():
    stat_menu()
    battle_stat_menu()

    target_array = []
    i_local_id = 0
    game_print("clear_text")
    game_print("Avaible attack targets. V")
    for i in characters["enemys"]:

        i_local_id += 1
        
        char_name = characters["enemys"][i]["name"]
        char_lv = characters["enemys"][i]["level"]
        char_hp = characters["enemys"][i]["health"]
        char_max_hp = characters["enemys"][i]["max_health"]



        print_name = (f"{char_name.capitalize()} LV:{char_lv} | ({char_hp}/{char_max_hp})")
        game_print("Target ID: " + str(i_local_id) + " | Target: " + print_name)


        target_array.append(i)
    if i_local_id != 1:
        while True:
            input_id = game_input("ID of target to attack: ")
            if input_id.isdigit():
                input_id = int(input_id)
                if input_id <= i_local_id and input_id > 0:
                    game_print("clear_text")
                    return target_array[input_id - 1]
                else:
                    game_print("Invalid")
            else:
                game_print("Invalid")
    else:
        game_print("clear_text")
        return target_array[0]

def select_move_type():
    while True:
        stat_menu()
        battle_stat_menu()
        game_print("clear_text")
        game_print("Move choice options: attack / item / run")
        select_input = game_input("").lower()

        if select_input == "run":
            return "run"
        if select_input == "item":
            usable = False
            for i in inventory:
                if raw_item_value[i]["consumable"] == True:
                    usable = True
            if usable == True:
                selected_combat_item = item_combat_selector()
                if selected_combat_item != "back":

                    do_item_combat(selected_combat_item)
                    return
            else:
                game_print("No usable items")
                game_input("")
        else:
            chosen_attack = choose_attack()
            if chosen_attack != "back":
                do_attack("player",choose_attack_target(),chosen_attack)
                return

def item_combat_selector():
    while True:
        stat_menu()
        battle_stat_menu()
        i_num = 0
        usable_items = []
        game_print("clear_text")
        game_print("Input (Back) to go back to choices")
        game_print("Usable items. V")
        for i in inventory:
            if raw_item_value[i]["consumable"] == True:
                i_num += 1
                game_print("ID: " + str(i_num) + " | " + str(i))
                usable_items.append(i)

        selected_item_id = game_input("Insert Item ID to use: ")
        if selected_item_id == "back":
            return "back"
        if selected_item_id.isdigit():
            selected_item_id = int(selected_item_id)
            if selected_item_id <= i_num and selected_item_id > 0:
                selected_item = usable_items[selected_item_id - 1]
                return selected_item

def do_item_combat(combat_selected_item):
    global inventory
    inventory.remove(combat_selected_item)
    stat_menu()
    battle_stat_menu() 
    game_print(f"Used {combat_selected_item}")
    combat_item_effect(combat_selected_item)

    game_input("")
    return

def combat_item_effect(item):
    global characters
    if raw_item_value[item]["consumable_effect"][0] == "heal":
        characters["allied"]["player"]["health"] += raw_item_value[item]["consumable_effect"][1]
        if characters["allied"]["player"]["health"] > characters["allied"]["player"]["max_health"]:
            characters["allied"]["player"]["health"] = characters["allied"]["player"]["max_health"]
        stat_menu()
        battle_stat_menu()
        game_print(f"regained {raw_item_value[item]["consumable_effect"][1]} health")
    elif raw_item_value[item]["consumable_effect"][0] == "summon":
        char_to_summon = raw_item_value[item]["consumable_effect"][1]
        char_level = characters["allied"]["player"]["level"]

        ally_list = list(characters["allied"].keys()).remove("player")
        if ally_list == None:
            ally_list = range(1)
        smallest_number = -1
        for i in ally_list:
            if int(i) < smallest_number:
                smallest_number == int(i) - 1

        add_new_char_to_combat(smallest_number,char_to_summon,char_level,True)


        return

def do_attack(attacker,defender,chosen_attack):
    global characters

    #gets name & allegiance of both attacker and defender
    #-----------------------------
    if check_if_ally(attacker) == True:
        attacker_allegiance = "allied"
    else:
        attacker_allegiance = "enemys"
    attacker_name = characters[attacker_allegiance][attacker]["name"]
    attacker_level = characters[attacker_allegiance][attacker]["level"]

    if check_if_ally(defender) == True:
        defender_allegiance = "allied"
    else:
        defender_allegiance = "enemys"
    defender_name = characters[defender_allegiance][defender]["name"]
    defender_level = characters[defender_allegiance][defender]["level"]

    #-----------------------------

    status_effect_attack_modifier = 1
    if "broken-guard" in characters[defender_allegiance][defender]["status_effects"]:
        status_effect_attack_modifier += 0.2
    if "off-balance" in characters[attacker_allegiance][attacker]["status_effects"]:
        status_effect_attack_modifier -= 0.2

    if attacker_name == characters["allied"]["player"]["name"]:
        base_damage = random.randint(move_stats["player"][chosen_attack][0],move_stats["player"][chosen_attack][1])
        damage_to_deal = int(base_damage * characters["allied"]["player"]["power_modifier"] * status_effect_attack_modifier)

        did_status_effect = give_status_effects(defender_allegiance,defender,move_stats["player"][chosen_attack][2])

    else:
        base_damage = random.randint(move_stats["enemys"][chosen_attack][0],move_stats["enemys"][chosen_attack][1])
        enemy_power_modifier = (attacker_level * 0.2) + 0.8
        damage_to_deal = int(base_damage * enemy_power_modifier * status_effect_attack_modifier)

        did_status_effect = give_status_effects(defender_allegiance,defender,move_stats["enemys"][chosen_attack][2])


    #deals damage
    characters[defender_allegiance][defender]["health"] -= damage_to_deal

    stat_menu()
    battle_stat_menu()
    
    game_print(str(attacker_name).capitalize() + " attacked " + str(defender_name).capitalize() + " with " + str(chosen_attack).capitalize() + "!")
    game_print(f"Dealt damage {damage_to_deal}!")
    if did_status_effect[0]:
        game_print(f"Applied {did_status_effect[2]} {did_status_effect[1]}")

    game_input("")

    if characters[defender_allegiance][defender]["health"] <= 0:
        character_died(defender_allegiance,defender)
    return

def give_status_effects(allegiance,char,effect : list):
    global characters
    if effect != []:
        effect_amount = random.choice(effect[1])
        effect_type = effect[0]
        if effect_amount > 0:
            if effect[0] in characters[allegiance][char]["status_effects"]:
                characters[allegiance][char]["status_effects"][effect[0]] += effect_amount
                return [True,effect_type,effect_amount]
            else:
                characters[allegiance][char]["status_effects"][effect[0]] = effect_amount
                return [True,effect_type,effect_amount]
        
    return [False]

def character_died(allegiance,char):
    global exp_gain
    global gold_gain
    global inventory
    global characters

    level = characters[allegiance][char]["level"]

    if char == "player":
        player_died()
        return
    else:
        exp_gain += int(enemy_stats[characters[allegiance][char]["name"]]["exp"] + ((level - 1) * enemy_stats[characters[allegiance][char]["name"]]["exp"] * 0.2))
        gold_gain += int(enemy_stats[characters[allegiance][char]["name"]]["gold"] + ((level - 1) * enemy_stats[characters[allegiance][char]["name"]]["gold"] * 0.2))

        drops_var = random.choice(enemy_stats[characters[allegiance][char]["name"]]["drops"])
        drop_amount = random.choice(drops_var[0])
        drop_item = drops_var[1]

        for i in range(drop_amount):
            inventory.append(drop_item)

        if drop_amount != 0:
            game_print(characters[allegiance][char]["name"] + " Has died dropped: " + str(drop_amount) + " " + drop_item)
            game_input("")
        characters[allegiance].pop(char)



        if characters["enemys"] == {}:
            victory()
        return

def victory(): 
    global battle_over

    stat_menu()

    game_print("Battle over. Well done :)")
    #rewards for winning
    game_print("EXP gained: " + str(exp_gain))
    game_print("Gold gained: " + str(gold_gain))
    characters["allied"]["player"]["exp"] += exp_gain
    characters["allied"]["player"]["gold"] += gold_gain

    battle_over = True

def player_died():
    global area
    global battle_over

    game_print("You lost. To bad so sad :(")
    game_print("Lost half your Gold")

    characters["allied"]["player"]["health"] = characters["allied"]["player"]["max_health"]
    characters["allied"]["player"]["gold"] = int(characters["allied"]["player"]["gold"] / 2)

    area = "home"

    battle_over = True
    return

#loaders
def game_start_up():
    global existing_buttons 
    global primary_game_state
    global characters
    global inventory

    characters["allied"] = deepcopy(allied_starting_value)
    characters["allied"]["player"]["max_health"] = characters["allied"]["player"]["starting_max_health"]
    characters["allied"]["player"]["health"] = characters["allied"]["player"]["max_health"]
    inventory = []

    primary_game_state = "main_menu character_creation"

def load_save_file():
    global area
    global inventory
    global characters

    characters["allied"] = save_file_date["allied_char"]
    area = save_file_date["area"]
    inventory = save_file_date["inventory"]

def button_loader():
    global existing_buttons
    existing_buttons = {}
    #main menu buttons
    if "main_menu" == primary_game_state:
        existing_buttons = main_menu_buttons

    elif "save_files" in primary_game_state:
        existing_buttons = save_file_selector_buttons

    elif "character_creation" in primary_game_state:
        existing_buttons = character_creation_buttons

    elif "class_selection" in primary_game_state:
        existing_buttons = {    
        "return_button" : {
        "start" : 100,
        "top" : 550,
        "width" : 200,
        "height" : 100,
        "colour" : "white",
        "text" : "return",
        "text_size" : 24,
        "text_colour" : "black",
        "effect" : "go_to",
        "effect_2" : "main_menu character_creation",

    }}
        i_num = 0
        for i in char_choice_class:
            temp_button = {}
            temp_button["start"] = 100 + i_num * 350
            temp_button["top"] = 100
            temp_button["width"] = 200
            temp_button["height"] = 100
            temp_button["colour"] = "white"
            temp_button["text"] = i
            temp_button["text_size"] = 24
            temp_button["text_colour"] = "black"
            temp_button["effect"] = "class_choice_button"
            temp_button["effect_2"] = i
            existing_buttons[i] = temp_button
            i_num += 1
    elif "game" == primary_game_state:
        existing_buttons = main_game_ui_buttons
    elif "game map" == primary_game_state:
        i_num = 0
        for i in areas:
            temp_button = {}
            temp_button["start"] = 100 + i_num * 200
            temp_button["top"] = (screen_y/2) + 250 * math.sin(i_num * 90)
            temp_button["width"] = 200
            temp_button["height"] = 24
            temp_button["colour"] = "white"
            temp_button["text"] = i
            temp_button["text_size"] = 24
            temp_button["text_colour"] = "black"
            temp_button["effect"] = "map"
            temp_button["effect_2"] = i
            existing_buttons[i] = temp_button
            i_num += 1
    elif "game inventory" == primary_game_state:
        existing_buttons = inventory_buttons

while running:
    button_loader()
#Main menu stuff
    if "main_menu" in primary_game_state:        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                pygame.key.stop_text_input()
                place_writting_in = ""

                button_effect, button_effect_2, button = is_button_pressed()
                if button_effect == "start":
                    primary_game_state = "main_menu save_files"

                elif button_effect == "quit":
                    running = False       

                elif button_effect == "go_to":
                    primary_game_state = button_effect_2

                elif button_effect == "start_save_file":
                    save_file_date = data_loader(button, "save_data")
                    active_save_file = button
                    if save_file_date == None:
                        game_start_up()
                    else:
                        load_save_file()
                        primary_game_state = "game"

                elif button_effect == "delete_save":
                    data_writer(button_effect_2,"save_data",None)
                
                elif button_effect == "start_game":
                    for i in char_class_stats[characters["allied"]["player"]["class"]]["starting_gear"]:
                        inventory.append(i)
                    primary_game_state = "game"
                
                elif button_effect == "selector":
                    if button_effect_2 == "class":
                        primary_game_state = "main_menu class_selection"
                        
                    elif button_effect_2 == "name":
                        pygame.key.start_text_input()
                        place_writting_in = "name_selector"


                elif button_effect == "class_choice_button":
                    characters["allied"]["player"]["class"] = button_effect_2
                    primary_game_state = "main_menu character_creation"

            #text writting down below
            elif event.type == pygame.TEXTINPUT:
                if place_writting_in == "":
                    pass
                elif place_writting_in == "name_selector":
                    if len(characters["allied"]["player"]["name"]) < 8:
                        characters["allied"]["player"]["name"] += event.text
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    place_writting_in = ""
                elif event.key == pygame.K_BACKSPACE:
                    if place_writting_in == "name_selector" and place_writting_in != "":
                        if characters["allied"]["player"]["name"] != "":
                            characters["allied"]["player"]["name"] = characters["allied"]["player"]["name"][: -1]
#Game stuff
    elif "game" in primary_game_state:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                pygame.key.stop_text_input()
                place_writting_in = ""

                button_effect, button_effect_2, button = is_button_pressed()
                if button_effect == "open_map":
                    primary_game_state = "game map"

                elif button_effect == "open_inventory":
                    primary_game_state = "game inventory"

                elif button_effect == "map":
                    primary_game_state = "game"
                    area = button_effect_2

                elif button_effect == "go_to":
                    primary_game_state = button_effect_2

                elif button_effect == "save":
                    save_game()
        main_screen("")
        #main_screen(game_input(""))
        characters["allied"]["player"]["play_time"] += 1
#Other stuff
    update_visual()
    pygame.display.flip()
    clock.tick(30) #fps limit
pygame.quit()