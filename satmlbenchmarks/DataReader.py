import json
import base64
import array
import random
import gzip
from collections import namedtuple

class DataReader():
    __version__ = 1.0
    DataPoint = namedtuple("DataPoint", ["n", "m", "seed", "dist", "nbunsat", "ref", "sol"])
    # Full datapoint encoding is (dist, seed, uuref, uusol)

    def __init__(self):
        pass
        
    def loadData(self, dataFile):
        global __version__
        self._rawData = None
        self._dataFile = dataFile
        try:
            with gzip.open(dataFile, "r") as f:
                self._rawData = json.loads(f.read())
        except Exception as e:
            print(f"Error with file {dataFile}: {e}\n Aborting.")
            raise e
        
        if "version" not in self._rawData:
            raise Exception("Version number not in data")

        if float(self._rawData["version"]) > self.__version__:
            raise Exception(f"Version mismatch")
        self._versionFile = float(self._rawData["version"]) 

        if "n" not in self._rawData:
            raise Exception("Missing number of variables in data")
        self._n = int(self._rawData["n"])        

        if "m" not in self._rawData:
            raise Exception("Missing number of clauses in data")
        self._m = int(self._rawData["m"])        

        if "name" not in self._rawData:
            raise Exception("Missing name of data set in data")
        self._dataName = self._rawData["name"]

        if "data" not in self._rawData:
            raise Exception("Missing Data in the dataset !!")
        self._data = self._rawData["data"] 

    def dataFileName(self):
        return self._dataFile

    def dataName(self):
        return self._dataName
    
    def n(self):
        return self._n

    def m(self):
        return self._m

    @staticmethod
    def _encodeBitChain(chainOfBits):
        length = len(chainOfBits)
        for c in chainOfBits:
            assert c in ['0','1']
        toret = array.array('b')
        i = 0
        while i < int(length / 7):
            toret.append(int(chainOfBits[i*7:i*7+7], 2))
            i += 1
        if length - i*7 > 0:
            assert length - i*7 < 7
            toret.append(int(chainOfBits[i*7:length].ljust(7,'0'), 2))
        toret = base64.standard_b64encode(toret).decode('ascii')
        return toret, length

    @staticmethod
    def _decodeBitChain(chainOfUU, length):
        data = base64.standard_b64decode(chainOfUU)[:length].decode()
        data = [ord(c) for c in data]
        data = "".join([bin(c)[2:].zfill(7) for c in data])
        return data[:length]

    @staticmethod
    def genRandomAsList(n, m = None, s = None):
        if m is None:
            m = int(n * 4.26)
        if s is None:
            s = random.randint(1, 1e10)
        k = 3

        rs = random.getstate()
        random.seed(s)
        clauses = []
        for nc in range(0,m):
            c = []
            while len(c) < k:
                l = (random.randint(1,n)) * (1 if random.randint(0,1) else -1)
                if not l in c and not -l in c:
                    c.append(l)
            clauses.append(c)
        random.setstate(rs)
        return clauses
    
    def getCNFFromSeed(self, s):
        return self.genRandomAsList(self._n, self._m, s)

    def shuffleExamples(self):
        random.shuffle(self._data)

    def getExamples(self):
        if self._rawData is None:
            raise Exception("The raw data was not loaded (error in the __init__ phase?)")

        for e in self._data:
            if len(e) == 0: # This is just a seed collection
                yield self.DataPoint(self._n, self._m, e, None, None, None, None)
            else:
                seed, dist, nbunsat, uuref, uusol = e
                yield self.DataPoint(self._n, self._m, seed, dist, nbunsat,
                                     self._decodeBitChain(uuref, self._n),
                                     self._decodeBitChain(uusol, self._n))

    def _selfCheck(self, e):
        if e.dist is not None:
            assert len(e.ref) == self._n 
            assert len(e.sol) == self._n
            dist = 0
            for i in range(self._n):
                if e.ref[i] != e.sol[i]:
                    dist += 1
            assert dist == e.dist

            _clauses = self.genRandomAsList(e.n, e.m, e.seed) 
            for c in _clauses:
                clauseTrue = False
                for l in c:
                    if (l < 0 and e.sol[abs(l) - 1] == "0") or (l > 0 and e.sol[abs(l) - 1] == "1"):
                        clauseTrue = True
                        break
                assert clauseTrue
        
            nbunsatclauses = 0
            for c in _clauses:
                clauseTrue = False
                for l in c:
                    if (l < 0 and e.ref[abs(l) - 1] == "0") or (l > 0 and e.ref[abs(l) - 1] == "1"):
                        clauseTrue = True
                        break
                if not clauseTrue:
                    nbunsatclauses += 1

            assert nbunsatclauses == e.nbunsat


    def __len__(self):
        if self._rawData is None:
            raise Exception("The raw data was not loaded (error in the __init__ phase?)")
        return len(self._data)

if __name__ == "__main__":
    ''' When launched at the command line, checks all the data (and shows how to traverse 
        the benchs)'''
    data = DataReader()
    print("Checking all the examples")
    for e in data.getExamples():
        data._selfCheck(e)
    print("Checked.")

