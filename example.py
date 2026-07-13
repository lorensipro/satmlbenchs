import satmlbenchmarks

print("List of available datasets:")
for fd in satmlbenchmarks.getFilesDescriptions():
    print("  -", fd.file, ":", fd.description)

print()
df = satmlbenchmarks.getFilesDescriptions()[0]  # Work on the first dataset
print(f"Reading the datafile {df.file} for {df.description}")
data = satmlbenchmarks.getDataReader(df.file)

print()
print("We have", len(data), "examples")
print()

data.shuffleExamples() # Examples are originally sorted by distance, shuffle them
example = next(data.getExamples()) # Getting the first example from the dataset

print("Example of informations for one datapoint")
print("-----------------------------------------")
print(f"number of variables                        : {example.n}")
print(f"number of clauses                          : {example.m}")
print(f"distance to solution                       : {example.dist}")
print(f"number of unsat clauses                    : {example.nbunsat}")
print(f"initial assignment                         : {example.ref}")
print(f"closest solution to the initial assignement: {example.sol}")
print(f"seed to regenerate the SAT formula         : {example.seed}")

print()
# Generating the CNF formula from the seed as a list of clauses
print("SAT formula: ", data.genRandomAsList(n=example.n, m=example.m, s=example.seed))