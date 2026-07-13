
from .DataReader import DataReader
from collections import namedtuple
import os

__version__ = 1.0

__files__ = ["data-250-1065-uniform-5-25.json.gz", 
             "data-250-1065-uniform-5-250.json.gz", 
             "data-seeds-sat-250-1065.json.gz"]

__descriptions__ = ["SAT Random perfect moves with 250 variables and 1065 clauses, moves up to 25 flips.",
                    "SAT Random perfect moves with 250 variables and 1065 clauses, moves up to 250 flips.",
                    "SAT Random seeds for re-generating SAT formulas with 250 variables and 1065 clauses. No moves."]

def getFilesDescriptions():
    ''' Returns a set of namedtuples of FD(file=FILE, description=DESCRIPTION) available in the archive '''
    FD = namedtuple("FD", ["file", "description"])
    return [FD(*z) for z in zip(__files__, __descriptions__)]

def getDataReader(file):
    ''' Returns a datareader for the given file'''
    dr = DataReader()
    this_dir, _ = os.path.split(__file__)
    dr.loadData(os.path.join(this_dir,"data",file))
    return dr

