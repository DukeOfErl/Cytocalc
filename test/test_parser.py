from cytocalc.csmparser import CSMParser

# run from root of repo
data_dir = 'test/testfiles'


def test_simFile_parsing():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + '/reportFiles/bead1.txt')
    # file has 3 frames
    assert len(sim.frames) == 3
    assert sim.frames[0].time == 50.1
