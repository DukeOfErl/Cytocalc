from math import isclose

from cytocalc.csmparser import CSMParser

# run from root of repo
data_dir = "test/testfiles/reportFiles/"


def test_bead2D():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + "report_bead2D.txt")
    assert len(sim.frames) == 3
    frame1 = sim.frames[0]
    assert frame1.time == 50.1
    assert list(frame1.data.columns) == ["class", "identity", "posX", "posY", "posZ"]
    assert len(frame1.data) == 3


def test_aster3D():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + "report_aster3D.txt")
    assert len(sim.frames) == 11
    frame1 = sim.frames[0]
    assert isclose(frame1.time, 0.0)
    assert list(frame1.data.columns) == ["class", "identity", "posX", "posY", "posZ"]
    assert len(frame1.data) == 3
    assert isclose(frame1.data["posZ"].iloc[0], -3.1412)


def test_beadPosition3D():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + "report_beadPosition3D.txt")
    assert len(sim.frames) == 11
    frame3 = sim.frames[2]
    assert frame3.time == 0.1
    assert list(frame3.data.columns) == ["class", "identity", "posX", "posY", "posZ"]
    assert len(frame3.data) == 10
    assert isclose(frame3.data["class"].iloc[1], 1)


def test_beadSingles3D():
    parser = CSMParser()
    try:
        parser.parse_simFile(data_dir + "report_beadSingles3D.txt")
    except NotImplementedError:
        assert True


def test_fiber3D():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + "report_fiber3D.txt")
    assert len(sim.frames) == 6
    frame5 = sim.frames[4]
    assert isclose(frame5.time, 4.00)
    assert len(frame5.data) == 6
    assert len(frame5.data.columns) == 12


def test_fiberAge3D():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + "report_fiberAge3D.txt")
    assert len(sim.frames) == 6
    frame1 = sim.frames[0]
    assert isclose(frame1.time, 0.00)
    assert len(frame1.data) == 2
    assert len(frame1.data.columns) == 7
    assert isclose(frame1.data["avg_age"].iloc[0], 0.0)


def test_fiberBendingEnergy3D():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + "report_fiberBendingEnergy3D.txt")
    assert len(sim.frames) == 6
    frame6 = sim.frames[5]
    assert isclose(frame6.time, 5.00)
    assert len(frame6.data) == 2
    assert len(frame6.data.columns) == 5
    assert isclose(frame6.data["sum"].iloc[1], 0.0405)


def test_fiberConfineForce3D():
    parser = CSMParser()
    sim = parser.parse_simFile(data_dir + "report_fiberConfineForce3D.txt")
    assert len(sim.frames) == 6
    frame2 = sim.frames[1]
    assert isclose(frame2.time, 1.00)
    assert len(frame2.data) == 22
    assert len(frame2.data.columns) == 7
    assert isclose(frame2.data["forceZ"].iloc[0], 0.0)
