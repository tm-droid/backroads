--!strict
-- Where things are on each vehicle, and the change between metres and studs.
-- Points are in the model's own metres: x right, y forward, z up, from the ground between the axles.
local Specs = require(script.Parent.Specs)

export type Seat = { x: number, y: number, z: number }
export type Layout = {
	eye: Vector3,
	seats: { Vector3 }, -- where the hips go, driver first: 0.21 ahead of the eyes and 0.77 below
	hull: { { size: Vector3, at: Vector3 } }, -- collision boxes, metres
	roof: number, -- height of the headliner over the driver, metres
	grip: { at: Vector3, tilt: number, radius: number }, -- steering wheel
}

local Rig = {}
Rig.STUD = 0.28 -- metres in one stud
Rig.GRAVITY = 9.81 / Rig.STUD

Rig.Layouts = {
	Sedan = {
		eye = Vector3.new(-0.365, -0.13, 1.16),
		seats = {
			Vector3.new(-0.365, 0.08, 0.39),
			Vector3.new(0.365, 0.08, 0.39),
			Vector3.new(-0.36, -0.78, 0.40),
			Vector3.new(0.36, -0.78, 0.40),
		},
		roof = 1.377,
		hull = {
			{ size = Vector3.new(1.70, 4.55, 0.62), at = Vector3.new(0, -0.08, 0.56) },
			{ size = Vector3.new(1.40, 2.10, 0.50), at = Vector3.new(0, -0.45, 1.12) },
		},
		grip = { at = Vector3.new(-0.365, 0.33, 0.86), tilt = 24, radius = 0.185 },
	},
	Pickup = {
		eye = Vector3.new(-0.42, -0.02, 1.47),
		seats = { Vector3.new(-0.42, 0.19, 0.70), Vector3.new(0.42, 0.19, 0.70) },
		roof = 1.739,
		hull = {
			{ size = Vector3.new(1.90, 5.30, 0.68), at = Vector3.new(0, -0.10, 0.80) },
			{ size = Vector3.new(1.60, 1.60, 0.65), at = Vector3.new(0, 0.35, 1.46) },
		},
		grip = { at = Vector3.new(-0.42, 0.385, 1.06), tilt = 30, radius = 0.20 },
	},
	Hatchback = {
		eye = Vector3.new(-0.335, -0.215, 1.155),
		seats = {
			Vector3.new(-0.335, -0.005, 0.385),
			Vector3.new(0.335, -0.005, 0.385),
			Vector3.new(-0.33, -0.89, 0.38),
			Vector3.new(0.33, -0.89, 0.38),
		},
		roof = 1.346,
		hull = {
			{ size = Vector3.new(1.62, 3.87, 0.62), at = Vector3.new(0, 0.045, 0.55) },
			{ size = Vector3.new(1.32, 2.30, 0.46), at = Vector3.new(0, -0.45, 1.13) },
		},
		grip = { at = Vector3.new(-0.335, 0.312, 0.80), tilt = 24, radius = 0.188 },
	},
	Van = {
		eye = Vector3.new(-0.47, 0.42, 1.63),
		seats = { Vector3.new(-0.47, 0.63, 0.86), Vector3.new(0.47, 0.63, 0.86) },
		roof = 1.948,
		hull = {
			{ size = Vector3.new(1.98, 5.10, 0.79), at = Vector3.new(0, -0.12, 0.845) },
			{ size = Vector3.new(1.72, 3.60, 0.82), at = Vector3.new(0, -0.82, 1.65) },
		},
		grip = { at = Vector3.new(-0.47, 0.838, 1.232), tilt = 40, radius = 0.203 },
	},
} :: { [string]: Layout }

-- Where a towed car's front axle hangs: metres behind the truck's middle, and above the road
Rig.HOOK = { back = 3.95, up = 0.40 }

-- Metres in the model to studs in the car's own space (x right, y up, -z forward).
function Rig.point(p: Vector3): Vector3
	return Vector3.new(p.X, p.Z, -p.Y) / Rig.STUD
end

function Rig.size(s: Vector3): Vector3
	return Vector3.new(s.X, s.Z, s.Y) / Rig.STUD
end

-- From the model's origin to the centre of mass, where the root part sits.
function Rig.centre(spec: Specs.Spec): CFrame
	return CFrame.new(Rig.point(Vector3.new(0, spec.wheelbase * (spec.front - 0.5), spec.height)))
end

-- Wheel hubs at rest, studs from the model's origin: front left, front right, rear left, rear right.
function Rig.hub(spec: Specs.Spec, i: number): Vector3
	local x = if i % 2 == 1 then -spec.track / 2 else spec.track / 2
	local y = if i <= 2 then spec.wheelbase / 2 else -spec.wheelbase / 2
	return Rig.point(Vector3.new(x, y, spec.radius))
end

-- A solid box with the spec's turning resistance about each axis.
function Rig.body(spec: Specs.Spec): Vector3
	local k = 12 / spec.mass
	local yaw, pitch, roll = spec.inertia.yaw * k, spec.inertia.pitch * k, spec.inertia.roll * k
	local wide, long, high =
		(yaw + roll - pitch) / 2, (yaw + pitch - roll) / 2, (pitch + roll - yaw) / 2
	return Rig.size(
		Vector3.new(
			math.sqrt(math.max(wide, 0.2)),
			math.sqrt(math.max(long, 0.2)),
			math.sqrt(math.max(high, 0.05))
		)
	)
end

-- The car's solid boxes, in metres. The big one is cut at the axles: past them, its lowest part (`low`) ignores the
-- ground, or the bumper catches on the edge of the road on the way out of a ditch and hangs the wheels in the air.
export type Solid = { size: Vector3, at: Vector3, low: boolean }
Rig.LIP = 0.35
function Rig.solids(kind: string, spec: Specs.Spec): { Solid }
	local list: { Solid } = {}
	for i, box in Rig.Layouts[kind].hull do
		if i > 1 then
			table.insert(list, { size = box.size, at = box.at, low = false })
			continue
		end
		local wide, high = box.size.X, box.size.Z
		local back, front = box.at.Y - box.size.Y / 2, box.at.Y + box.size.Y / 2
		local floor, axle = box.at.Z - high / 2, spec.wheelbase / 2
		local function add(from: number, to: number, bottom: number, top: number, low: boolean)
			table.insert(list, {
				size = Vector3.new(wide, to - from, top - bottom),
				at = Vector3.new(box.at.X, (from + to) / 2, (bottom + top) / 2),
				low = low,
			})
		end
		add(-axle, axle, floor, floor + high, false)
		add(axle, front, floor + Rig.LIP, floor + high, false)
		add(axle, front, floor, floor + Rig.LIP, true)
		add(back, -axle, floor + Rig.LIP, floor + high, false)
		add(back, -axle, floor, floor + Rig.LIP, true)
	end
	return list
end

return Rig
