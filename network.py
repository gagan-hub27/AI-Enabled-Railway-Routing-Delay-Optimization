class Station:
    def __init__(self, station_id, name, attributes=None):
        self.id = station_id
        self.name = name
        self.attributes = attributes or {}

class TrackSegment:
    def __init__(self, from_station, to_station, length, capacity, speed_limit, attributes=None):
        self.from_station = from_station
        self.to_station = to_station
        self.length = length
        self.capacity = capacity
        self.speed_limit = speed_limit
        self.attributes = attributes or {}

class RailwayNetwork:
    def __init__(self):
        self.stations = {}       # id → Station
        self.segments = []       # list of TrackSegment

    def add_station(self, station: Station):
        self.stations[station.id] = station

    def add_segment(self, segment: TrackSegment):
        self.segments.append(segment)

    def get_neighbors(self, station_id):
        return [seg for seg in self.segments if seg.from_station == station_id]

    def __repr__(self):
        return f"<RailwayNetwork stations={len(self.stations)} segments={len(self.segments)}>"
