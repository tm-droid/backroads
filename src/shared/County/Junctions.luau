--!strict
-- Where roads and driveways meet: rounded corners, the tarmac that fills the mouth, stop lines, and the clear
-- triangle a waiting driver needs to see along the other road.
local Classes = require(script.Parent.Classes)
local Roads = require(script.Parent.Roads)

local Junctions = {}

export type Leg = {
	road: Roads.Road,
	major: Roads.Road,
	tie: Roads.Tie,
	start: boolean, -- the road starts here (or else ends here)
	edge: number, -- edge of the other road's tarmac
	trim: number, -- distance from the other road's centre at which this road's own mesh takes over
	stop: number, -- distance at which traffic waits
	lo: number, -- the mouth, as stations on the other road
	hi: number,
	radius: number,
	right: { { number } }, -- edge of the mouth, from the other road round the corner: right as you leave
	left: { { number } },
	zone: Zone?,
}
export type Zone = { x: { number }, z: { number }, road: string, eye: { number } }

local RADIUS = {
	highway = 60,
	state = 38,
	county = 34,
	main = 24,
	street = 22,
	lane = 26,
	ramp = 40,
	drive = 11,
}

-- A point t along the leg from the other road's centre and o across, right as you leave.
function Junctions.point(leg: Leg, t: number, o: number): (number, number)
	if leg.start then
		return Roads.point(leg.road, t, o)
	end
	return Roads.point(leg.road, leg.road.len - t, -o)
end

local function legSurface(leg: Leg, t: number, o: number): number
	if leg.start then
		return Roads.surface(leg.road, t, o)
	end
	return Roads.surface(leg.road, leg.road.len - t, -o)
end

-- Width of the leg's tarmac on the side that is right (or left) as you leave.
function Junctions.half(leg: Leg, t: number, right: boolean): number
	local r = leg.road
	return Roads.read(
		r,
		if right == leg.start then r.pr else r.pl,
		if leg.start then t else r.len - t
	)
end

-- Height of the finished surface in the mouth: the other road's slope, easing into the leg's own.
function Junctions.height(leg: Leg, x: number, z: number): number
	local ms, mo = Roads.project(leg.major, x, z)
	local s, o = Roads.project(leg.road, x, z)
	local t = if leg.start then s else leg.road.len - s
	local out = math.abs(mo) - leg.edge
	local a = Roads.surface(leg.major, ms, math.clamp(mo, -leg.edge - 6, leg.edge + 6))
	local b = legSurface(leg, t, if leg.start then o else -o)
	local w = math.clamp(out / math.max(8, leg.trim - leg.edge), 0, 1)
	return a + (b - a) * w * w * (3 - 2 * w)
end

local function corner(leg: Leg, right: boolean): (number, number, { { number } })
	local major, side, r = leg.major, leg.tie.side, leg.radius
	local sign = if right then 1 else -1
	-- Slide along the leg until the middle of the corner circle is one radius from both edges
	local lo, hi = 0, math.min(500, leg.road.len)
	local ms = leg.tie.s
	for _ = 1, 30 do
		local t = (lo + hi) / 2
		local x, z = Junctions.point(leg, t, sign * (Junctions.half(leg, t, right) + r))
		local s, o = Roads.refine(major, x, z, ms)
		ms = s
		if side * o < leg.edge + r then
			lo = t
		else
			hi = t
		end
	end
	local t = (lo + hi) / 2
	local half = Junctions.half(leg, t, right)
	local cx, cz = Junctions.point(leg, t, sign * (half + r))
	local s = Roads.refine(major, cx, cz, ms)
	local ax, az = Roads.point(major, s, side * leg.edge)
	local bx, bz = Junctions.point(leg, t, sign * half)
	local from, to = math.atan2(az - cz, ax - cx), math.atan2(bz - cz, bx - cx)
	local turn = (to - from + math.pi) % (2 * math.pi) - math.pi
	local ra, rb =
		math.sqrt((ax - cx) ^ 2 + (az - cz) ^ 2), math.sqrt((bx - cx) ^ 2 + (bz - cz) ^ 2)
	local points = {}
	local count = if leg.road.drive then 5 else 9
	for i = 0, count do
		local f = i / count
		local a, d = from + turn * f, ra + (rb - ra) * f
		points[i + 1] = { cx + math.cos(a) * d, cz + math.sin(a) * d }
	end
	return s, t, points
end

local function zone(leg: Leg): Zone
	local major, s = leg.major, leg.tie.s
	local limit = Roads.part(major, s).limit
	local far = Classes.sightDistance(limit)
	local eye = Roads.read(major, major.line, s) + 16
	local ex, ez = Junctions.point(leg, eye, -Junctions.half(leg, eye, false) / 2)
	local xs, zs = { ex }, { ez }
	local a, b = math.max(0, s - far), math.min(major.len, s + far)
	local steps = math.ceil((b - a) / 50)
	for i = 0, steps do
		local x, z = Roads.at(major, a + (b - a) * i / steps)
		table.insert(xs, x)
		table.insert(zs, z)
	end
	return { x = xs, z = zs, road = leg.road.id, eye = { ex, ez } }
end

-- True within `margin` of a clear triangle.
function Junctions.inZone(zones: { Zone }, x: number, z: number, margin: number): boolean
	for _, area in zones do
		local px, pz, n = area.x, area.z, #area.x
		if (px[1] - x) ^ 2 + (pz[1] - z) ^ 2 < 900 ^ 2 then
			local inside = false
			local j = n
			for i = 1, n do
				local ax, az, bx, bz = px[i], pz[i], px[j], pz[j]
				if (az > z) ~= (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax then
					inside = not inside
				end
				if margin > 0 then
					local dx, dz = bx - ax, bz - az
					local f = math.clamp(
						((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz + 1e-9),
						0,
						1
					)
					if (ax + dx * f - x) ^ 2 + (az + dz * f - z) ^ 2 < margin * margin then
						return true
					end
				end
				j = i
			end
			if inside then
				return true
			end
		end
	end
	return false
end

function Junctions.leg(r: Roads.Road, start: boolean): Leg
	local tie = (if start then r.first else r.last) :: Roads.Tie
	local major = tie.road
	local edge = Roads.read(major, if tie.side > 0 then major.pr else major.pl, tie.s)
	local class = Roads.part(r, if start then 0 else r.len).class
	local leg: Leg = {
		road = r,
		major = major,
		tie = tie,
		start = start,
		edge = edge,
		trim = 0,
		stop = edge + 9,
		lo = 0,
		hi = 0,
		radius = if r.radius > 0 then r.radius else RADIUS[class],
		right = {},
		left = {},
	}
	local s1, t1, right = corner(leg, true)
	local s2, t2, left = corner(leg, false)
	leg.right, leg.left = right, left
	leg.lo, leg.hi = math.min(s1, s2), math.max(s1, s2)
	leg.trim = math.max(t1, t2) + 2
	if not r.drive then
		leg.zone = zone(leg)
	end
	return leg
end

function Junctions.all(list: { Roads.Road }): { Leg }
	local legs = {}
	for _, r in list do
		if r.first and r.first.kind == "T" then
			table.insert(legs, Junctions.leg(r, true))
		end
		if r.last and r.last.kind == "T" then
			table.insert(legs, Junctions.leg(r, false))
		end
	end
	return legs
end

-- The wedge of tarmac between the bypass and a ramp, as pairs of points: bypass edge, ramp edge.
function Junctions.gore(r: Roads.Road): { { number } }
	local rows = {}
	for _, tie in { r.first :: Roads.Tie, r.last :: Roads.Tie } do
		if tie.kind == "merge" then
			for t = 0, math.min(460, r.len), 8 do
				local s = if tie == r.first then t else r.len - t
				local x, z = Roads.point(r, s, -Roads.read(r, r.pl, s))
				local ms, mo = Roads.project(tie.road, x, z)
				local edge = tie.side
					* Roads.read(tie.road, if tie.side > 0 then tie.road.pr else tie.road.pl, ms)
				if math.abs(mo) - math.abs(edge) > 10 then
					break
				end
				local bx, bz = Roads.point(tie.road, ms, edge)
				table.insert(rows, {
					bx,
					Roads.surface(tie.road, ms, edge),
					bz,
					x,
					Roads.surface(r, s, -Roads.read(r, r.pl, s)),
					z,
				})
			end
		end
	end
	return rows
end

return Junctions
