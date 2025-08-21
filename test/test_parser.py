from cytocalc.csmparser import CSMParser

# run from root of repo
data_dir = 'test/testfiles'


def test_simFile_parsing():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + '/reportFiles/bead1.txt')
    print(sim)
