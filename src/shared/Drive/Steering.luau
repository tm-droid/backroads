--!strict
-- Turns a key, stick or finger into a steering angle the way hands would.
local Specs = require(script.Parent.Specs)
local Tyre = require(script.Parent.Tyre)

local Steering = {}

-- The most lock that is any use at this speed: more only makes the front tyres slide.
function Steering.limit(spec: Specs.Spec, speed: number, grip: number): number
	local v = math.max(math.abs(speed), 1)
	local bend = math.atan(spec.wheelbase * grip * 9.81 / (v * v))
	return math.min(1, (bend + math.atan(Tyre.PEAK_ANGLE) * 0.8) / spec.maxSteer)
end

--[[
input: -1 to 1. slide: angle in radians between where the car points and where it goes, positive
when it moves to its right. `precise` is true for sticks and wheels, which already move smoothly.
]]
function Steering.step(
	spec: Specs.Spec,
	now: number,
	input: number,
	speed: number,
	slide: number,
	grip: number,
	precise: boolean,
	relaxed: boolean,
	dt: number
): number
	local limit = if precise and not relaxed then 1 else Steering.limit(spec, speed, grip)
	local goal = input * limit
	if relaxed and math.abs(speed) > 5 then
		-- Steer into a slide for players who are still learning to
		local help = math.clamp(slide / spec.maxSteer, -0.7, 0.7)
			* math.clamp((math.abs(slide) - 0.05) * 12, 0, 1)
		goal = math.clamp(goal + help, -1, 1)
	end
	if precise then
		return now + (goal - now) * (1 - math.exp(-14 * dt))
	end
	-- Hands: quicker when unwinding, slower at speed
	local pace = 2.4 / (1 + math.abs(speed) / 22)
	local unwinding = math.abs(goal) < math.abs(now) or goal * now < 0
	local most = pace * (if unwinding then 1.9 else 1) * dt
	return now + math.clamp(goal - now, -most, most)
end

return Steering
