import pathlib
from yaml import load, Loader


def data_loader(name_of_data_file):
    parent_path = pathlib.Path(__file__).parent.resolve()
    path_of_data = parent_path / (name_of_data_file + ".yml")

    with open(path_of_data ,"r") as f:
        data = load(f, Loader=Loader)
    return data.split()

data = data_loader("input")

data_amounter = {}
for i in data:
    if not i in data_amounter.keys():
        data_amounter[i] = 1
    else:
        data_amounter[i] = data_amounter[i] + 1
print(data_amounter)

def get_highest():
    global data_amounter
    highestNum = None
    highestAmount = 999999999
    for i in data_amounter.keys():
        if data_amounter[i] < highestAmount:
            print(data_amounter[i])
            highestNum = i
            highestAmount = data_amounter[i]

    data_amounter[highestNum] = 9999999999
    return highestNum

one = get_highest()
two = get_highest()
three = get_highest()
print(one, two, three)
print(int(one) * int(two) * int(three))