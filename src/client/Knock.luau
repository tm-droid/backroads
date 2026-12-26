--!strict
-- Our car against the moving traffic. The engine's own answer to a car that a script moves was to throw ours in the air.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fleet = require(Shared.Fleet)
local Rig = require(Shared.Drive.Rig)
local Strike = require(Shared.Drive.Strike)
local Traffic = require(script.Parent.Traffic)

local Knock = { hard = 0 } -- m/s of the last blow; whoever plays it sets it back to 0
local M = Rig.STUD
local KIND: { [string]: Fleet.Kind } = {}
for _, k in Fleet do
	KIND[k.name] = k
end
local PART = 2.5 / M -- studs a second: how fast two cars that overlap are parted

local function box(cf: CFrame, long: number, wide: number): Strike.Box
	local look = cf.LookVector * Vector3.new(1, 0, 1)
	look = if look.Magnitude > 1e-3 then look.Unit else Vector3.zAxis
	return {
		x = cf.X,
		z = cf.Z,
		hx = look.X,
		hz = look.Z,
		long = long / 2 / M,
		wide = wide / 2 / M,
	}
end

function Knock.step(kind: string, root: BasePart, origin: CFrame)
	local hull = Rig.Layouts[kind].hull[1]
	local base = root.CFrame * origin
	local mine = box(base * CFrame.new(Rig.point(hull.at)), hull.size.Y, hull.size.X)
	for _, car in Traffic.cars do
		local other = car.root
		if not other or (other.Position - root.Position).Magnitude > 60 then
			continue
		end
		local k = KIND[car.kind]
		if math.abs(other.Position.Y - root.Position.Y) > (k.high / 2 + 0.6) / M then
			continue -- on the bridge above, or under it
		end
		local touch = Strike.meet(mine, box(other.CFrame, k.long - 0.1, k.wide))
		if not touch then
			continue
		end
		-- At the height of our own middle, so that it turns the car but does not tip it
		local at = Vector3.new(touch.x, root.Position.Y, touch.z)
		local past = root:GetVelocityAtPosition(at) - other.CFrame.LookVector * car.speed
		local mass = root.AssemblyMass
		local x, z = Strike.blow(
			mine,
			touch,
			past.X,
			past.Z,
			mass,
			mass * (hull.size.X ^ 2 + hull.size.Y ^ 2) / 12 / M ^ 2,
			PART
		)
		if x ~= 0 or z ~= 0 then
			local blow = Vector3.new(x, 0, z)
			root:ApplyImpulseAtPosition(blow, at)
			Knock.hard = math.max(Knock.hard, blow.Magnitude / mass * M)
		end
	end
end

return Knock
