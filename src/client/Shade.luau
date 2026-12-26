--!strict
-- The soft dark under a car. The engine only draws the sun's own shadow, and without this a car seems to hover.
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Shared = ReplicatedStorage:WaitForChild("Shared")
local Fleet = require(Shared.Fleet)
local Models = require(Shared.Models)

local Shade = {}
local STUD = 0.28
local OVER = 1.25 -- the picture reaches this much past the body
local UP = CFrame.new(0, 0.09, 0) -- above the paint on the road
local AWAY = CFrame.new(0, -4000, 0)

-- For one of the vehicles in Fleet. May wait for the picture
function Shade.new(kind: string, parent: Instance): BasePart?
	local size
	for _, k in Fleet do
		size = if k.name == kind then k else size
	end
	local part = size and Models.flat("under")
	if part then
		part.Name = "Shade"
		part.Size = Vector3.new(size.wide * OVER / STUD, 0.01, size.long * OVER / STUD)
		part.CFrame = AWAY
		part.Parent = parent
	end
	return part
end

-- base: a car's place on the ground, midway between its axles
function Shade.at(base: CFrame): CFrame
	return base * UP
end

-- Where the ground lies under a car whose wheels hang this far from rest (studs: front left, front right, rear left,
-- rear right), seen from the car itself; nil when it is off the ground
function Shade.ground(drop: { number }, track: number, wheelbase: number, travel: number): CFrame?
	if math.min(drop[1], drop[2], drop[3], drop[4]) > travel * 0.95 / STUD then
		return nil
	end
	local nose, tail = (drop[1] + drop[2]) / 2, (drop[3] + drop[4]) / 2
	local left, right = (drop[1] + drop[3]) / 2, (drop[2] + drop[4]) / 2
	return CFrame.new(0, -(nose + tail) / 2, 0)
		* CFrame.Angles(
			math.atan((tail - nose) * STUD / wheelbase),
			0,
			math.atan((left - right) * STUD / track)
		)
end

return Shade
