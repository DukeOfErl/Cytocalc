from cytocalc.csmparser import CSMParser

# run from root of repo
data_dir = 'test/testfiles'


def test_simFile_parsing():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + '/reportFiles/report_bead2D.txt')
    assert len(sim.frames) == 3
    frame1 = sim.frames[0]
    assert frame1.time == 50.1
    assert list(frame1.data.columns) == ["class", "identity", "posX", "posY", "posZ"]
    assert len(frame1.data) == 3
