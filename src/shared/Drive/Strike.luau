--!strict
-- Hitting a car that is not ours to push. Moved by script, it tossed the player's car metres into the air when the
-- engine worked it out, so the blow is worked out here: flat along the road, at the point where they touch. It can shove
-- a car, stop it and spin it round, never throw it over. Plain numbers in any one unit; x and z as on the map.
local Strike = {}
export type Box = {
	x: number, -- the middle
	z: number,
	hx: number, -- where it points, length 1
	hz: number,
	long: number, -- half its length
	wide: number, -- half its width
}
export type Touch = { nx: number, nz: number, depth: number, x: number, z: number }

local function corners(b: Box): { { number } }
	local list = {}
	for _, s in { { 1, 1 }, { 1, -1 }, { -1, 1 }, { -1, -1 } } do
		table.insert(list, {
			b.x + b.hx * b.long * s[1] - b.hz * b.wide * s[2],
			b.z + b.hz * b.long * s[1] + b.hx * b.wide * s[2],
		})
	end
	return list
end
local function inside(b: Box, x: number, z: number): boolean
	local dx, dz = x - b.x, z - b.z
	return math.abs(dx * b.hx + dz * b.hz) <= b.long + 1e-3
		and math.abs(dz * b.hx - dx * b.hz) <= b.wide + 1e-3
end

-- Where box a touches box b, how deep, and the way out for a. Nil if they are apart.
function Strike.meet(a: Box, b: Box): Touch?
	local dx, dz = a.x - b.x, a.z - b.z
	local nx, nz, depth = 0, 0, math.huge
	for _, axis in { { a.hx, a.hz }, { -a.hz, a.hx }, { b.hx, b.hz }, { -b.hz, b.hx } } do
		local ux, uz = axis[1], axis[2]
		local reach = 0
		for _, box in { a, b } do
			reach += box.long * math.abs(box.hx * ux + box.hz * uz) + box.wide * math.abs(
				box.hx * uz - box.hz * ux
			)
		end
		local off = dx * ux + dz * uz
		local over = reach - math.abs(off)
		if over <= 0 then
			return nil
		end
		if over < depth then
			local side = if off >= 0 then 1 else -1
			nx, nz, depth = ux * side, uz * side, over
		end
	end
	local x, z, n = 0, 0, 0
	for _, pair in { { a, b }, { b, a } } do
		for _, c in corners(pair[1]) do
			if inside(pair[2], c[1], c[2]) then
				x, z, n = x + c[1], z + c[2], n + 1
			end
		end
	end
	if n == 0 then
		x, z, n = (a.x + b.x) / 2, (a.z + b.z) / 2, 1
	end
	return { nx = nx, nz = nz, depth = depth, x = x / n, z = z / n }
end

-- The blow to a: an impulse for its middle's mass and its inertia round the upright axis. vx, vz is how fast its touching
-- point moves past b's. ease is how fast, at most, two cars that overlap are parted.
local GRIP = 0.25 -- metal along metal
function Strike.blow(
	a: Box,
	t: Touch,
	vx: number,
	vz: number,
	mass: number,
	inertia: number,
	ease: number
): (number, number)
	local rx, rz = t.x - a.x, t.z - a.z
	local function give(ux: number, uz: number): number
		return 1 / (1 / mass + (rz * ux - rx * uz) ^ 2 / inertia)
	end
	local short = math.min(t.depth * 6, ease) - (vx * t.nx + vz * t.nz)
	if short <= 0 then
		return 0, 0
	end
	local push = short * give(t.nx, t.nz)
	local tx, tz = -t.nz, t.nx
	local rub = math.clamp(-(vx * tx + vz * tz) * give(tx, tz), -GRIP * push, GRIP * push)
	return t.nx * push + tx * rub, t.nz * push + tz * rub
end

return Strike
