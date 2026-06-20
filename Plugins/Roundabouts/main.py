import math

from ETS2LA.Plugin import Author, ETS2LAPlugin, PluginDescription
from ETS2LA.Utils.translator import _

from Modules.Traffic.classes import Vehicle
from Plugins.AR.classes import Circle, Color, Coordinate, Line
from Plugins.Map.classes import Position as MapPosition, Prefab
from Plugins.Roundabouts.settings import settings
from Plugins.Roundabouts.ui import SettingsPage


class Plugin(ETS2LAPlugin):
    description = PluginDescription(
        name=_("Roundabouts & Junctions"),
        version="1.0",
        description=_(
            "Yields to priority traffic at the next roundabout or intersection, "
            "stopping at the give-way line until the way is clear."
        ),
        modules=["TruckSimAPI", "Traffic"],
        tags=["Base", "Speed Control"],
        fps_cap=10,
    )

    author = Author(
        name="Baptiste-Boin",
        url="https://github.com/Baptiste-Boin",
        icon="https://avatars.githubusercontent.com/u/0?v=4",
    )

    pages = [SettingsPage]

    yielding = False

    def init(self):
        self.api = self.modules.TruckSimAPI

    def clear(self):
        self.tags.stop_in = -1
        if settings.visualize:
            self.tags.AR = []
        if self.yielding and settings.announce:
            self.notify(_("Junction clear, proceeding."), "success")
        self.yielding = False

    def all_vehicles(self) -> list[Vehicle]:
        vehicles: list[Vehicle] = self.modules.Traffic.run() or []
        extra = self.tags.merge(self.tags.vehicles)
        if extra:
            try:
                vehicles = vehicles + [
                    self.modules.Traffic.create_vehicle_from_dict(v) for v in extra
                ]
            except Exception:
                pass
        return vehicles

    def conflicting_vehicles(self, box, center) -> list[Vehicle]:
        conflicts = []
        for vehicle in self.all_vehicles():
            try:
                if vehicle.speed < settings.min_vehicle_speed:
                    continue

                vx, vz = vehicle.position.x, vehicle.position.z
                if math.hypot(vx - center[0], vz - center[1]) > settings.yield_radius:
                    continue

                in_box = box.is_in(MapPosition(vx, vz, 0), offset=settings.box_offset)
                if not in_box:
                    path = vehicle.get_path_for(settings.lookahead_time) or []
                    enters = any(
                        box.is_in(MapPosition(p.x, p.z, 0), offset=settings.box_offset)
                        for p in path[::2]
                    )
                    if not enters:
                        continue

                conflicts.append(vehicle)
            except Exception:
                continue
        return conflicts

    def run(self):
        api = self.api.run()
        if not api or "truckPlacement" not in api:
            return

        prefab = self.tags.merge(self.tags.next_intersection)
        distance = self.tags.merge(self.tags.next_intersection_distance)

        if not isinstance(prefab, Prefab):
            self.clear()
            return

        try:
            distance = float(distance)
        except (TypeError, ValueError):
            self.clear()
            return

        if distance < 0 or distance > settings.approach_distance:
            self.clear()
            return

        try:
            box = prefab.bounding_box
            center = ((box.min_x + box.max_x) / 2, (box.min_y + box.max_y) / 2)
        except Exception:
            self.clear()
            return

        conflicts = self.conflicting_vehicles(box, center)

        if conflicts:
            stop_distance = max(0.0, distance - settings.stop_margin)
            self.tags.stop_in = stop_distance
            self.tags.roundabout_yield = True
            if not self.yielding and settings.announce:
                self.notify(
                    _("Yielding to {count} vehicle(s) at the junction.").format(
                        count=len(conflicts)
                    ),
                    "warning",
                )
            self.yielding = True
        else:
            if self.yielding and settings.announce:
                self.notify(_("Junction clear, proceeding."), "success")
            self.yielding = False
            self.tags.stop_in = -1
            self.tags.roundabout_yield = False

        if settings.visualize:
            truck_y = api["truckPlacement"].get("coordinateY", 0.0)
            self.visualize(box, center, conflicts, truck_y)

    def visualize(self, box, center, conflicts, truck_y=0.0):
        ar = []
        corners = [
            (box.min_x, box.min_y),
            (box.max_x, box.min_y),
            (box.max_x, box.max_y),
            (box.min_x, box.max_y),
        ]
        color = (
            Color(r=255, g=180, b=60, a=120)
            if self.yielding
            else Color(r=120, g=255, b=120, a=80)
        )
        for i in range(4):
            a = corners[i]
            b = corners[(i + 1) % 4]
            ar.append(
                Line(
                    start=Coordinate(x=a[0], y=truck_y, z=a[1]),
                    end=Coordinate(x=b[0], y=truck_y, z=b[1]),
                    color=color,
                    thickness=4,
                )
            )

        for vehicle in conflicts:
            ar.append(
                Circle(
                    center=Coordinate(
                        x=vehicle.position.x,
                        y=vehicle.position.y,
                        z=vehicle.position.z,
                    ),
                    radius=14,
                    fill=Color(r=255, g=80, b=80, a=60),
                    color=Color(r=255, g=80, b=80, a=140),
                )
            )

        self.tags.AR = ar
