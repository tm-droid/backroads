--!strict
--!native
--!optimize 2
-- Turns the road list into smooth centre lines with heights, banking and widths, and answers questions about them.
-- Offsets are measured across the road: right of the direction of travel is positive.
local Classes = require(script.Parent.Classes)
local Land = require(script.Parent.Land)

local Roads = {}

export type Tie = { road: Road, s: number, side: number, kind: "T" | "merge" }
export type Span = { a: number, b: number, kind: string, name: string, over: string }
export type Part = { s: number, class: string, name: string, limit: number }
export type Road = {
	id: string,
	n: number,
	ds: number,
	len: number,
	x: { number },
	z: { number },
	hx: { number }, -- heading
	hz: { number },
	k: { number }, -- 1 / bend radius, right positive
	y: { number },
	bank: { number }, -- right positive: the left side is higher
	line: { number }, -- edge line, from the centre
	med: { number }, -- half the middle strip
	pl: { number }, -- edge of the tarmac, left and right
	pr: { number },
	rl: { number }, -- edge of the gravel or pavement
	rr: { number },
	parts: { Part },
	spans: { Span },
	first: Tie?,
	last: Tie?,
	control: string,
	radius: number,
	drive: string?, -- the place a driveway belongs to
	surface: string?, -- overrides the class surface
}

local STEP = 4
local abs, max, min, sqrt = math.abs, math.max, math.min, math.sqrt
local smooth = Land.smooth

-- Position, heading and height at a distance along a road.
local function at(r: Road, s: number): (number, number, number, number, number)
	local t = math.clamp(s / r.ds, 0, r.n - 1.0001)
	local i = t // 1
	local f = t - i
	local a, b = i + 1, i + 2
	return r.x[a] + (r.x[b] - r.x[a]) * f,
		r.z[a] + (r.z[b] - r.z[a]) * f,
		r.hx[a] + (r.hx[b] - r.hx[a]) * f,
		r.hz[a] + (r.hz[b] - r.hz[a]) * f,
		if r.y[1] then r.y[a] + (r.y[b] - r.y[a]) * f else 0
end
Roads.at = at

-- One of the per-sample lists, read between samples.
local function read(r: Road, list: { number }, s: number): number
	local t = math.clamp(s / r.ds, 0, r.n - 1.0001)
	local i = t // 1
	return list[i + 1] + (list[i + 2] - list[i + 1]) * (t - i)
end
Roads.read = read

-- The point a distance along and an offset across.
function Roads.point(r: Road, s: number, o: number): (number, number)
	local x, z, hx, hz = at(r, s)
	return x - hz * o, z + hx * o
end

-- Improves a first guess of the nearest station. Returns station, offset, and distance (which also counts past the ends).
local function refine(r: Road, x: number, z: number, s: number): (number, number, number)
	for _ = 1, 4 do
		local px, pz, hx, hz = at(r, s)
		local step = (x - px) * hx + (z - pz) * hz
		s = math.clamp(s + math.clamp(step, -14, 14), 0, r.len)
		if abs(step) < 0.02 then
			break
		end
	end
	local px, pz, hx, hz = at(r, s)
	local dx, dz = x - px, z - pz
	local o = dz * hx - dx * hz
	return s, o, sqrt(dx * dx + dz * dz)
end
Roads.refine = refine

-- Distance past the outer edge of a road, or past its end: negative on it.
function Roads.past(r: Road, s: number, o: number, d: number): number
	local side = abs(o) - read(r, if o >= 0 then r.rr else r.rl, s)
	local beyond = d * d - o * o
	if beyond > 0.25 and (s < 0.5 or s > r.len - 0.5) then
		beyond = sqrt(beyond)
		return if side > 0 then sqrt(side * side + beyond * beyond) else beyond
	end
	return side
end

function Roads.project(r: Road, x: number, z: number): (number, number, number)
	local best, home = 1e18, 1
	for i = 1, r.n, 3 do
		local d = (r.x[i] - x) ^ 2 + (r.z[i] - z) ^ 2
		if d < best then
			best, home = d, i
		end
	end
	return refine(r, x, z, (home - 1) * r.ds)
end

function Roads.part(r: Road, s: number): Part
	local found = r.parts[1]
	for _, p in r.parts do
		if p.s <= s then
			found = p
		end
	end
	return found
end

function Roads.class(r: Road, s: number): Classes.Class
	return Classes.list[Roads.part(r, s).class]
end

-- Slope outwards from the centre, left and right: rain runs off both ways on a straight, one way in a bend.
local function slopes(bank: number): (number, number)
	local c = Classes.CROWN
	local e = abs(bank)
	local inner, outer = -max(c, e), if e >= c then e else -c + 2 * e
	if bank >= 0 then
		return outer, inner
	end
	return inner, outer
end

-- Height of the road surface, carried on past its edges at the same slope.
function Roads.surface(r: Road, s: number, o: number): number
	local l, rt = slopes(read(r, r.bank, s))
	return read(r, r.y, s) + (if o >= 0 then o * rt else -o * l)
end

-- Centre line: straights joined by round bends.
local function layout(
	points: { { number } }
): ({ number }, { number }, { number }, { number }, { number }, number, number)
	type Piece = { len: number, x: number, z: number, a: number, k: number }
	local pieces: { Piece } = {}
	local px, pz = points[1][1], points[1][2]
	for i = 2, #points do
		local q = points[i]
		local a = math.atan2(q[2] - pz, q[1] - px)
		local far = sqrt((q[1] - px) ^ 2 + (q[2] - pz) ^ 2)
		if i == #points then
			table.insert(pieces, { len = far, x = px, z = pz, a = a, k = 0 })
			break
		end
		local n = points[i + 1]
		local a2 = math.atan2(n[2] - q[2], n[1] - q[1])
		local turn = (a2 - a + math.pi) % (2 * math.pi) - math.pi
		local t = q[3] * math.tan(abs(turn) / 2)
		assert(
			t <= far + 0.01,
			("bend at %d, %d is too wide for the space before it"):format(q[1], q[2])
		)
		table.insert(pieces, { len = far - t, x = px, z = pz, a = a, k = 0 })
		px, pz = q[1] - math.cos(a) * t, q[2] - math.sin(a) * t
		table.insert(
			pieces,
			{ len = q[3] * abs(turn), x = px, z = pz, a = a, k = math.sign(turn) / q[3] }
		)
		px, pz = q[1] + math.cos(a2) * t, q[2] + math.sin(a2) * t
	end
	local total = 0
	for _, p in pieces do
		total += p.len
	end
	local n = max(3, math.round(total / STEP) + 1)
	local ds = total / (n - 1)
	local x, z, hx, hz, k =
		table.create(n), table.create(n), table.create(n), table.create(n), table.create(n)
	local j, start = 1, 0
	for i = 1, n do
		local s = (i - 1) * ds
		while j < #pieces and s > start + pieces[j].len do
			start += pieces[j].len
			j += 1
		end
		local p = pieces[j]
		local d = min(s - start, p.len)
		local a = p.a + p.k * d
		if p.k == 0 then
			x[i], z[i] = p.x + math.cos(p.a) * d, p.z + math.sin(p.a) * d
		else
			x[i] = p.x + (math.sin(a) - math.sin(p.a)) / p.k
			z[i] = p.z - (math.cos(a) - math.cos(p.a)) / p.k
		end
		hx[i], hz[i], k[i] = math.cos(a), math.sin(a), p.k
	end
	return x, z, hx, hz, k, n, ds
end

-- Banking: full through the bend, brought in and out on the straights either side.
local function banking(r: Road)
	local left, right = table.create(r.n, 0), table.create(r.n, 0)
	for i = 1, r.n do
		local p = Roads.part(r, (i - 1) * r.ds)
		local most = Classes.list[p.class].bank
		local e = min(most, (p.limit * Classes.MPH) ^ 2 * abs(r.k[i]) / Classes.GRAVITY * 0.55)
		if e > 0.012 then
			if r.k[i] > 0 then
				right[i] = e
			else
				left[i] = e
			end
		end
	end
	local rate = 0.06 / 150 * r.ds
	for _, list in { left, right } do
		for i = 2, r.n do
			list[i] = max(list[i], list[i - 1] - rate)
		end
		for i = r.n - 1, 1, -1 do
			list[i] = max(list[i], list[i + 1] - rate)
		end
	end
	for i = 1, r.n do
		local s = (i - 1) * r.ds
		-- Flat where the road meets another at a junction
		local calm = min(
			if r.first and r.first.kind == "T" then smooth(20, 110, s) else 1,
			if r.last and r.last.kind == "T" then smooth(20, 110, r.len - s) else 1
		)
		r.bank[i] = (right[i] - left[i]) * calm
	end
end

local function widths(r: Road)
	local function size(class: string): { number }
		local c = Classes.list[class]
		local line = c.lane * c.lanes
		local pave = line + c.shoulder
		return { line, pave, pave + max(c.gravel, c.walk) }
	end
	for i = 1, r.n do
		local s = (i - 1) * r.ds
		local p = Roads.part(r, s)
		local now = size(p.class)
		-- Ease from one width to the next where the road changes class
		for j, q in r.parts do
			if j > 1 and abs(s - q.s) < 40 then
				local a, b, t = size(r.parts[j - 1].class), size(q.class), smooth(-40, 40, s - q.s)
				for m = 1, 3 do
					now[m] = a[m] + (b[m] - a[m]) * t
				end
			end
		end
		local med = 0
		if p.class == "highway" then
			med = 1 + 12 * smooth(260, 640, s) * smooth(260, 640, r.len - s)
		end
		r.med[i], r.line[i] = med, med + now[1]
		r.pl[i], r.pr[i], r.rl[i], r.rr[i] = med + now[2], med + now[2], med + now[3], med + now[3]
		if p.class == "ramp" then
			r.pl[i], r.rl[i] = now[1] + 2, now[1] + 5
		end
	end
end

-- Heights: follow the land, but never steeper or more suddenly curved than the class and speed allow.
local GAP = 32
-- The speed a road's height line is shaped for: the limit, or less near a junction where everyone slows down.
function Roads.pace(r: Road, s: number): number
	local v = Roads.part(r, s).limit
	for _, tie in { r.first :: Tie, r.last :: Tie } do
		if tie.kind == "T" then
			local d = if tie == r.first then s else r.len - s
			v = min(v, 10 + sqrt(14 * max(0, d - 20)) / Classes.MPH)
		end
	end
	return v
end

-- `pin` gives a height the road must have at a station, `floor` one it must not go below.
type Rule = (s: number) -> number?
-- Finds the heights nearest the land that keep every slope and every change of slope inside its limit.
-- Each round solves for the whole road at once, then leans harder on the places still over their limit.
local function profile(r: Road, pin: Rule, floor: Rule, joins: { number })
	local m = max(5, math.round(r.len / GAP) + 1)
	local gap = r.len / (m - 1)
	local aim, low, hold = table.create(m), table.create(m), table.create(m)
	local steep, bend, hump = table.create(m), table.create(m), table.create(m) -- hump: the limit over a crest
	local base = (Classes.list[r.parts[1].class].smooth / gap) ^ 4
	local firm, firmTo = table.create(m, 0), table.create(m, 0) -- weight and target for change of height between knots
	local stiff, stiffTo = table.create(m, base), table.create(m, 0) -- and for change of slope
	local wet = table.create(m, 0)
	for i = 1, m do
		local s = (i - 1) * gap
		local x, z = at(r, s)
		low[i] = floor(s) or -1e9
		local fixed = pin(s)
		aim[i] = fixed or max(Land.ground(x, z) + 1.2, low[i])
		hold[i] = if fixed then 1e7 else 1
		steep[i] = Classes.list[Roads.part(r, s).class].grade * 0.95 * gap
		bend[i] = Classes.maxBend(Roads.pace(r, s)) * 0.9 * gap * gap
		hump[i] = bend[i]
		-- Near a side road, flat enough on top for a driver waiting there to see an oncoming car
		for _, join in joins do
			local far = Classes.sightDistance(Roads.part(r, join).limit)
			if abs(s - join) < far then
				hump[i] = min(hump[i], 8 * Classes.EYE / far ^ 2 * 0.9 * gap * gap)
			end
		end
	end
	local y = aim
	for _ = 1, 90 do
		-- Five-band equations: d is the middle, e and f the bands beside it
		local d, e, f, q = table.create(m), table.create(m, 0), table.create(m, 0), table.create(m)
		for i = 1, m do
			d[i] = hold[i] + wet[i]
			q[i] = hold[i] * aim[i] + (if wet[i] > 0 then wet[i] * low[i] else 0)
		end
		for i = 1, m - 1 do
			local w, t = firm[i], firmTo[i]
			d[i] += w
			d[i + 1] += w
			e[i] -= w
			q[i] -= w * t
			q[i + 1] += w * t
		end
		for i = 2, m - 1 do
			local w, t = stiff[i], stiffTo[i]
			d[i - 1] += w
			d[i] += 4 * w
			d[i + 1] += w
			e[i - 1] -= 2 * w
			e[i] -= 2 * w
			f[i - 1] += w
			q[i - 1] += w * t
			q[i] -= 2 * w * t
			q[i + 1] += w * t
		end
		for i = 1, m - 1 do
			local g = e[i] / d[i]
			d[i + 1] -= g * e[i]
			e[i + 1] -= g * f[i]
			q[i + 1] -= g * q[i]
			if i < m - 1 then
				local g2 = f[i] / d[i]
				d[i + 2] -= g2 * f[i]
				q[i + 2] -= g2 * q[i]
			end
		end
		y = table.create(m, 0)
		for i = m, 1, -1 do
			y[i] = (q[i] - e[i] * (y[i + 1] or 0) - f[i] * (y[i + 2] or 0)) / d[i]
		end
		for i = 1, m do
			if y[i] < low[i] - 0.02 then
				wet[i] = max(wet[i] * 2, 10)
			end
		end
		for i = 1, m - 1 do
			local c, most = y[i + 1] - y[i], min(steep[i], steep[i + 1])
			if abs(c) > most * 1.01 then
				firm[i] = min(1e7, max(firm[i] * 1.6, 1))
			end
			firmTo[i] = math.clamp(c, -most, most)
		end
		for i = 2, m - 1 do
			local c = y[i - 1] - 2 * y[i] + y[i + 1]
			local most = min(bend[i], bend[i - 1], bend[i + 1])
			local crest = min(hump[i], hump[i - 1], hump[i + 1])
			if c > most * 1.01 or c < -crest * 1.01 then
				stiff[i] = min(1e8, stiff[i] * 1.6)
			end
			stiffTo[i] = if stiff[i] > base then math.clamp(c, -crest, most) else 0
		end
	end
	Roads.spread(r, y, m, gap)
end

-- Runs a smooth curve through evenly spaced heights.
function Roads.spread(r: Road, y: { number }, m: number, gap: number)
	local function knot(i: number): number
		if i < 1 then
			return 2 * y[1] - y[2 - i]
		elseif i > m then
			return 2 * y[m] - y[2 * m - i]
		end
		return y[i]
	end
	for i = 1, r.n do
		local t = (i - 1) * r.ds / gap
		local j = min(m - 2, t // 1)
		local f = t - j
		local a, b, c, d = knot(j), knot(j + 1), knot(j + 2), knot(j + 3)
		r.y[i] = (
			(1 - f) ^ 3 * a
			+ (3 * f ^ 3 - 6 * f * f + 4) * b
			+ (-3 * f ^ 3 + 3 * f * f + 3 * f + 1) * c
			+ f ^ 3 * d
		) / 6
	end
end

local function blank(id: string): Road
	return {
		id = id,
		n = 0,
		ds = 1,
		len = 0,
		x = {},
		z = {},
		hx = {},
		hz = {},
		k = {},
		y = {},
		bank = {},
		line = {},
		med = {},
		pl = {},
		pr = {},
		rl = {},
		rr = {},
		parts = {},
		spans = {},
		control = "stop",
		radius = 0,
	}
end

function Roads.tie(major: Road, x: number, z: number, px: number, pz: number, merge: boolean): Tie
	-- px, pz: a point further along the joining road, to tell which side it comes from
	local s = Roads.project(major, x, z)
	local _, o = Roads.project(major, px, pz)
	return {
		road = major,
		s = s,
		side = if o >= 0 then 1 else -1,
		kind = if merge then "merge" else "T",
	}
end

-- Lays out one road. `byId` holds the roads already made, `all` the whole list.
function Roads.build(entry: any, byId: { [string]: Road }, all: { any }): Road
	local r = blank(entry.id)
	local points = table.clone(entry.points)
	local count = #points
	for _, last in { false, true } do
		local target = if last then entry.to else entry.from
		if target then
			local major = byId[target]
			local i, j = if last then count else 1, if last then count - 1 else 2
			local merge = entry.merge == (if last then "end" else "start")
			local tie =
				Roads.tie(major, points[i][1], points[i][2], points[j][1], points[j][2], merge)
			if last then
				r.last = tie
			else
				r.first = tie
			end
			if not merge then
				local x, z = at(major, tie.s)
				points[i] = { x, z }
			end
		end
	end
	r.x, r.z, r.hx, r.hz, r.k, r.n, r.ds = layout(points)
	r.len = r.ds * (r.n - 1)
	r.control, r.radius, r.drive, r.surface =
		entry.control or "stop", entry.radius or 0, entry.drive, entry.surface
	for i, p in entry.sections do
		local s = 0
		if i > 1 then
			s = Roads.project(r, p.near[1], p.near[2])
		end
		table.insert(r.parts, { s = s, class = p.class, name = p.name, limit = p.limit })
	end
	for _, b in entry.bridges or {} do
		local s = Roads.project(r, b.near[1], b.near[2])
		table.insert(r.spans, {
			a = s - b.length / 2,
			b = s + b.length / 2,
			kind = b.kind,
			name = b.name,
			over = b.over,
		})
	end
	banking(r)
	widths(r)
	if entry.bulb then
		-- A turning circle at the dead end
		local across = 33
		for i = 1, r.n do
			local far = r.len - across - (i - 1) * r.ds -- to the middle of the circle
			if abs(far) < across then
				local wide = sqrt(across * across - far * far)
				local edge = r.rl[i] - r.pl[i]
				r.pl[i], r.pr[i] = max(r.pl[i], wide), max(r.pr[i], wide)
				if far < 0 then
					r.pl[i], r.pr[i] = max(3, wide), max(3, wide)
				end
				r.rl[i], r.rr[i] = r.pl[i] + edge, r.pr[i] + edge
			end
		end
	end

	if entry.heights then
		for i = 1, r.n do
			r.y[i] = entry.heights((i - 1) * r.ds)
		end
		return r
	end
	local ties = {}
	for _, tie in { r.first :: Tie, r.last :: Tie } do
		local major = tie.road
		table.insert(
			ties,
			{ tie = tie, edge = read(major, if tie.side > 0 then major.pr else major.pl, tie.s) }
		)
	end
	local function pin(s: number): number?
		for _, t in ties do
			local d = if t.tie == r.first then s else r.len - s
			if t.tie.kind == "T" then
				if d < t.edge + 26 then
					local x, z = at(r, s)
					local ms, mo = Roads.project(t.tie.road, x, z)
					return Roads.surface(t.tie.road, ms, math.clamp(mo, -t.edge - 6, t.edge + 6))
				end
			elseif d < 420 then
				local x, z = at(r, s)
				local ms, mo = Roads.project(t.tie.road, x, z)
				if abs(mo) < 49 then
					return Roads.surface(t.tie.road, ms, mo)
				end
			end
		end
		return nil
	end
	local function floor(s: number): number?
		for _, span in r.spans do
			if s > span.a - 50 and s < span.b + 50 then
				local x, z = at(r, s)
				local under = byId[span.over]
				if not under then
					return Land.riverLevel(z) + 13
				end
				local us, _, d = Roads.project(under, x, z)
				return if d < 60 then read(under, under.y, us) + 20.5 else nil
			end
		end
		return nil
	end
	local joins = {}
	for _, other in all do
		local n = #other.points
		if other.from == r.id and other.merge ~= "start" then
			table.insert(joins, (Roads.project(r, other.points[1][1], other.points[1][2])))
		end
		if other.to == r.id and other.merge ~= "end" then
			table.insert(joins, (Roads.project(r, other.points[n][1], other.points[n][2])))
		end
	end
	profile(r, pin, floor, joins)
	return r
end

-- A straight driveway from the middle of a road out to a yard at height `top`.
function Roads.drive(
	id: string,
	place: string,
	major: Road,
	x: number,
	z: number,
	ex: number,
	ez: number,
	half: number,
	surface: string,
	top: number
): Road
	local r = blank(id)
	local tie = Roads.tie(major, x, z, ex, ez, false)
	local sx, sz = at(major, tie.s)
	r.x, r.z, r.hx, r.hz, r.k, r.n, r.ds = layout({ { sx, sz }, { ex, ez } })
	r.len = r.ds * (r.n - 1)
	r.first, r.drive, r.surface = tie, place, surface
	r.parts = { { s = 0, class = "drive", name = "", limit = 10 } }
	local edge = read(major, if tie.side > 0 then major.pr else major.pl, tie.s)
	local curb = Roads.surface(major, tie.s, tie.side * (edge + 4))
	for i = 1, r.n do
		local s = (i - 1) * r.ds
		r.y[i] = if s < edge + 4
			then Roads.surface(major, tie.s, tie.side * s)
			else curb + (top - curb) * math.clamp(
				(s - edge - 4) / max(1, r.len - edge - 8),
				0,
				1
			)
		r.bank[i], r.med[i], r.line[i] = 0, 0, half
		r.pl[i], r.pr[i], r.rl[i], r.rr[i] = half, half, half + 1, half + 1
	end
	return r
end

-- Where a ramp runs alongside, the bypass gives up its shoulder and the ramp's tarmac starts at the lane edge.
function Roads.joinRamps(list: { Road })
	for _, r in list do
		for _, tie in { r.first :: Tie, r.last :: Tie } do
			if tie.kind == "merge" then
				local major, right = tie.road, tie.side > 0
				local lo, hi = 1e9, -1e9
				for i = 1, r.n do
					local s = (i - 1) * r.ds
					local t = if tie == r.first then s else r.len - s
					local ms, mo = Roads.project(major, r.x[i], r.z[i])
					local lane = read(major, major.line, ms) + 1
					local room = abs(mo) - 8 - lane -- between the two edges
					if t < 460 and room < 16 then
						lo, hi = min(lo, ms), max(hi, ms)
						r.pl[i] = 8 + min(2, max(0, room))
						r.rl[i] = r.pl[i]
					end
					-- The extra lane starts as nothing and widens
					local open = smooth(0, 190, t)
					r.pr[i] = -8 + (r.pr[i] + 8) * open
					r.rr[i] = r.pr[i] + 3 * open
				end
				for i = 1, major.n do
					local s = (i - 1) * major.ds
					local near = smooth(lo - 60, lo, s) * (1 - smooth(hi, hi + 60, s))
					if near > 0 then
						local pave, rim =
							if right then major.pr else major.pl,
							if right then major.rr else major.rl
						local lane = major.line[i] + 1
						pave[i] += (lane - pave[i]) * near
						rim[i] = pave[i] + 4 * (1 - near)
					end
				end
			end
		end
	end
end

-- A grid of the map that lists the road pieces close to each square, for fast lookups.
export type Hit = { road: Road, s: number, o: number, d: number }
export type Index = { cells: { [number]: { { road: Road, i: number } } }, reach: number }
local CELL, STRIDE = 64, 5

function Roads.index(list: { Road }, reach: number): Index
	local cells: { [number]: { { road: Road, i: number } } } = {}
	for _, r in list do
		local here = if r.drive then min(reach, 70) else reach
		local span = math.ceil((here + CELL * 0.71) / CELL)
		for i = 1, r.n + STRIDE - 1, STRIDE do
			local j = min(i, r.n)
			local piece = { road = r, i = j }
			local cx, cz = r.x[j] // CELL, r.z[j] // CELL
			for a = cx - span, cx + span do
				for b = cz - span, cz + span do
					local dx = max(0, abs((a + 0.5) * CELL - r.x[j]) - CELL / 2)
					local dz = max(0, abs((b + 0.5) * CELL - r.z[j]) - CELL / 2)
					if dx * dx + dz * dz < here * here then
						local key = a * 8192 + b
						local box = cells[key]
						if not box then
							box = {}
							cells[key] = box
						end
						table.insert(box, piece)
					end
				end
			end
		end
	end
	return { cells = cells, reach = reach }
end

-- Every road near a point, with the station and offset on each. Roads are listed together in the grid, so one pass is enough.
function Roads.near(index: Index, x: number, z: number): { Hit }
	local box = index.cells[(x // CELL) * 8192 + z // CELL]
	local hits: { Hit } = {}
	if not box then
		return hits
	end
	local road: Road? = nil
	local best, home = 1e18, 1
	local function close()
		if road and best < (index.reach + 12) ^ 2 then
			local s, o, d = refine(road, x, z, (home - 1) * road.ds)
			table.insert(hits, { road = road, s = s, o = o, d = d })
		end
	end
	for _, piece in box do
		local r = piece.road
		if r ~= road then
			close()
			road, best = r, 1e18
		end
		local d = (r.x[piece.i] - x) ^ 2 + (r.z[piece.i] - z) ^ 2
		if d < best then
			best, home = d, piece.i
		end
	end
	close()
	return hits
end

return Roads
