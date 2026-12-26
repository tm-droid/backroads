--!strict
-- Breath on cold glass. It gathers when it is wet or cold out and the air inside stands still; warm air blown at the
-- glass, or an open window, takes it away again. 0 is clear, 1 is misted all over.
local Cabin = require(script.Parent.Cabin)

local Mist = {}

-- Degrees outside in October, by the hour: coldest before dawn
function Mist.outside(hour: number, rain: number, snow: number): number
	local day = 9 + 5 * math.cos((hour - 15) / 24 * 2 * math.pi)
	return if snow > 0.05 then math.min(day, 0) else day - 2 * rain
end

-- How hard the air blows at the glass, 0 to 1
function Mist.blow(s: Cabin.State, heat: number): number
	if s.key < 2 or s.fan == 0 then
		return 0
	end
	local share = if s.mode == 0 then 1 elseif s.mode == 1 then 0.25 else 0.12
	local warm = math.clamp((heat - 30) / 45, 0, 1) * s.temp / 4
	return s.fan / 4 * share * (0.45 + 0.55 * warm)
end

-- Where it would end up if nothing changed
function Mist.goal(
	s: Cabin.State,
	heat: number,
	outside: number,
	wet: number,
	people: number
): number
	local cold = math.clamp((16 - outside) / 16, 0, 1.2)
	local damp = (0.22 + 0.5 * wet) * cold * (0.8 + 0.3 * people)
	local open = 0
	for i = 1, 4 do
		open = math.max(open, s.windows[i], if s.doors[i] then 1 else 0)
	end
	return math.clamp(damp * 2.4 - 1.9 * Mist.blow(s, heat) - 1.2 * open, 0, 1)
end

function Mist.step(
	level: number,
	s: Cabin.State,
	heat: number,
	outside: number,
	wet: number,
	people: number,
	dt: number
): number
	local goal = Mist.goal(s, heat, outside, wet, people)
	local pace = if goal > level then 1 / 70 else 1 / 45 + Mist.blow(s, heat) / 12
	return if goal > level
		then math.min(goal, level + pace * dt)
		else math.max(goal, level - pace * dt)
end

return Mist
