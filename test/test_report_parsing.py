from cytocalc.csmparser import CSMParser
from math import isclose

# run from root of repo
data_dir = 'test/testfiles/reportFiles/'


def test_bead2D():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + 'report_bead2D.txt')
    assert len(sim.frames) == 3
    frame1 = sim.frames[0]
    assert frame1.time == 50.1
    assert list(frame1.data.columns) == ["class", "identity", "posX", "posY", "posZ"]
    assert len(frame1.data) == 3

def test_aster3D():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + 'report_aster3D.txt')
    assert len(sim.frames) == 11
    frame1 = sim.frames[0]
    assert isclose(frame1.time, 0.0)
    assert list(frame1.data.columns) == ["class", "identity", "posX", "posY", "posZ"]
    assert len(frame1.data) == 3
    assert isclose(frame1.data['posZ'].iloc[0], -3.1412) 

def test_beadPosition3D():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + 'report_beadPosition3D.txt')
    assert len(sim.frames) == 11
    frame3 = sim.frames[2]
    assert frame3.time == 0.1
    assert list(frame3.data.columns) == ["class", "identity", "posX", "posY", "posZ"]
    assert len(frame3.data) == 10
    assert isclose(frame3.data['class'].iloc[1], 1)

def test_beadSingles3D():
    parser = CSMParser()
    try:
        parser.parse_simFile(data_dir + 'report_beadSingles3D.txt')
    except NotImplementedError:
        assert True

def test_fiber3D():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + 'report_fiber3D.txt')
    assert len(sim.frames) == 6
    frame5 = sim.frames[4]
    assert isclose(frame5.time,4.00)
    assert len(frame5.data) == 6
    assert len(frame5.data.columns) == 12

def test_fiberAge3D():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + 'report_fiberAge3D.txt')
    assert len(sim.frames) == 6
    frame1 = sim.frames[0]
    assert isclose(frame1.time,0.00)
    assert len(frame1.data) == 2
    assert len(frame1.data.columns) == 7
    assert isclose(frame1.data['avg_age'].iloc[0], 0.0)
