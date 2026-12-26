--!strict
-- How fast a sensible driver takes each part of a line: slowing before bends, never past the limit.
-- Works in studs and studs a second. Used by traffic and by test drives.
local Pilot = {}
Pilot.SIDE = 2.3 / 0.28 -- sideways pull people put up with, studs/s2
Pilot.BRAKE = 2.4 / 0.28

-- `limits` gives the speed limit at each point
function Pilot.caps(line: { Vector3 }, limits: { number }, last: number?): { number }
	local caps = table.create(#line, 0)
	for i, p in line do
		local cap = limits[i]
		if i > 1 and i < #line then
			local a, b = p - line[i - 1], line[i + 1] - p
			local la, lb = math.sqrt(a.X * a.X + a.Z * a.Z), math.sqrt(b.X * b.X + b.Z * b.Z)
			if la > 0.01 and lb > 0.01 then
				local turn = math.abs(math.atan2(a.X * b.Z - a.Z * b.X, a.X * b.X + a.Z * b.Z))
				local bend = 2 * turn / (la + lb)
				if bend > 1e-5 then
					cap = math.min(cap, math.sqrt(Pilot.SIDE / bend))
				end
			end
		end
		caps[i] = cap
	end
	if last then
		caps[#line] = last
	end
	for i = #line - 1, 1, -1 do
		local far = (line[i + 1] - line[i]).Magnitude
		caps[i] = math.min(caps[i], math.sqrt(caps[i + 1] ^ 2 + 2 * Pilot.BRAKE * far))
	end
	return caps
end

return Pilot
