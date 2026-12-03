import pathlib
from yaml import load, Loader


def data_loader(name_of_data_file):
    parent_path = pathlib.Path(__file__).parent.resolve()
    path_of_data = parent_path / (name_of_data_file + ".yml")

    with open(path_of_data ,"r") as f:
        data = load(f, Loader=Loader)
    return data.split()

data = data_loader("input")