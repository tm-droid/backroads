--!strict
-- Lanes for traffic to follow, how they join up at junctions, and the quickest way between two places.
local Classes = require(script.Parent.Classes)
local Junctions = require(script.Parent.Junctions)
local Roads = require(script.Parent.Roads)

local Lanes = {}

export type Lane =
	{ id: string, road: string, way: number, index: number, from: number, to: number } -- stations; way is 1 or -1
export type Turn = {
	from: string,
	to: string,
	kind: string,
	exit: number,
	enter: number,
	control: string,
	points: { { number } },
}
type Edge = { to: string, cost: number }
export type Net = {
	lanes: { Lane },
	turns: { Turn },
	edges: { [string]: { Edge } },
	offset: (lane: Lane, s: number) -> number,
	point: (lane: Lane, s: number) -> (number, number, number, number, number),
}

local function lanesOf(class: string): number
	return Classes.list[class].lanes
end

local function key(road: string, way: number, s: number): string
	return ("%s|%d|%d"):format(road, way, math.round(s))
end

function Lanes.build(data: any): Net
	local byId: { [string]: Roads.Road } = data.byId
	local legs: { Junctions.Leg } = data.legs
	local function offset(lane: Lane, s: number): number
		local r = byId[lane.road]
		local class = Roads.part(r, 0).class
		if class == "ramp" then
			return 0
		end
		local med, line = Roads.read(r, r.med, s), Roads.read(r, r.line, s)
		return lane.way * (med + (line - med) * (lane.index - 0.5) / lanesOf(class))
	end
	local function point(lane: Lane, s: number): (number, number, number, number, number)
		local r = byId[lane.road]
		local o = offset(lane, s)
		local x, z = Roads.point(r, s, o)
		local _, _, hx, hz = Roads.at(r, s)
		return x, Roads.surface(r, s, o), z, hx * lane.way, hz * lane.way
	end

	local lanes: { Lane }, turns: { Turn } = {}, {}
	local stops: { [string]: { number } } = {} -- stations along each way where something joins
	local edges: { [string]: { Edge } } = {}
	local function mark(road: string, way: number, s: number): string
		local id = road .. "|" .. way
		stops[id] = stops[id] or {}
		table.insert(stops[id], math.round(s))
		return key(road, way, s)
	end
	local function link(a: string, b: string, cost: number)
		edges[a] = edges[a] or {}
		table.insert(edges[a], { to = b, cost = cost })
	end

	local trimmed: { [string]: { a: number, b: number } } = {}
	for _, r in data.roads do
		trimmed[r.id] = { a = 0, b = r.len }
	end
	for _, leg in legs do
		if leg.start then
			trimmed[leg.road.id].a = leg.stop
		else
			trimmed[leg.road.id].b = leg.road.len - leg.stop
		end
	end
	for _, r in data.roads :: { Roads.Road } do
		local class = Roads.part(r, 0).class
		for way = 1, -1, -2 do
			if class ~= "ramp" or way == 1 then
				for index = 1, lanesOf(class) do
					local t = trimmed[r.id]
					table.insert(lanes, {
						id = ("%s%s%d"):format(r.id, if way == 1 then "+" else "-", index),
						road = r.id,
						way = way,
						index = index,
						from = if way == 1 then t.a else t.b,
						to = if way == 1 then t.b else t.a,
					})
				end
				mark(r.id, way, 0)
				mark(r.id, way, r.len)
			end
		end
		-- Dead ends have room to turn round
		if class ~= "ramp" then
			if not r.last then
				link(mark(r.id, 1, r.len), mark(r.id, -1, r.len), 12)
			end
			if not r.first then
				link(mark(r.id, -1, 0), mark(r.id, 1, 0), 12)
			end
		end
	end
	-- On a slip road beside its main road: whichever of the two is under the wheels
	local function slip(a: Roads.Road, b: Roads.Road, x: number, z: number): number
		local sa, oa, da = Roads.project(a, x, z)
		local sb, ob, db = Roads.project(b, x, z)
		if Roads.past(a, sa, oa, da) < Roads.past(b, sb, ob, db) then
			return Roads.surface(a, sa, oa)
		end
		return Roads.surface(b, sb, ob)
	end
	-- The height comes from the road itself: a straight line from one end to the other hangs in the air over a hill
	local function curve(
		a: Lane,
		sa: number,
		b: Lane,
		sb: number,
		leg: Junctions.Leg?,
		into: number?, -- how far it holds the first direction, as a share of the straight way across
		leave: number?, -- and the last
		flat: boolean? -- without heights, for trying shapes
	): { { number } }
		local x1, y1, z1, hx1, hz1 = point(a, sa)
		local x2, y2, z2, hx2, hz2 = point(b, sb)
		local straight = math.sqrt((x2 - x1) ^ 2 + (z2 - z1) ^ 2)
		local pull, push = straight * (into or 0.4), straight * (leave or 0.4)
		local out = {}
		for i = 0, 8 do
			local t = i / 8
			local u = 1 - t
			local p, q, w, v = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
			local x = p * x1 + q * (x1 + hx1 * pull) + w * (x2 - hx2 * push) + v * x2
			local z = p * z1 + q * (z1 + hz1 * pull) + w * (z2 - hz2 * push) + v * z2
			table.insert(out, {
				x,
				if flat
					then 0
					elseif leg then Junctions.height(leg, x, z)
					else slip(byId[a.road], byId[b.road], x, z),
				z,
			})
		end
		return out
	end
	-- The sharpest bend in a turn, as a radius
	local function radius(points: { { number } }): number
		local least = math.huge
		for i = 2, #points - 1 do
			local a, b, c = points[i - 1], points[i], points[i + 1]
			local ax, az, bx, bz = b[1] - a[1], b[3] - a[3], c[1] - b[1], c[3] - b[3]
			local bend = math.abs(math.atan2(ax * bz - az * bx, ax * bx + az * bz))
			local long = (math.sqrt(ax * ax + az * az) + math.sqrt(bx * bx + bz * bz)) / 2
			least = math.min(least, long / math.max(bend, 1e-6))
		end
		return least
	end
	-- The gentlest turn whose inner wheels stay off the corner. arc is the corner on the inside, side 1 to the right and
	-- -1 to the left
	local GENTLE, CLEAR = 24, 3.3 -- studs: more than this is no better
	local function tight(
		a: Lane,
		sa: number,
		b: Lane,
		sb: number,
		leg: Junctions.Leg,
		arc: { { number } },
		side: number
	): { { number } }
		local into, out, most = 0.4, 0.4, -math.huge
		for first = 0.2, 0.81, 0.1 do
			for last = 0.2, 0.81, 0.1 do
				local points = curve(a, sa, b, sb, leg, first, last, true)
				local least = math.huge
				for i = 1, #points - 1 do
					local p, q = points[i], points[i + 1]
					local dx, dz = q[1] - p[1], q[3] - p[3]
					local long = math.sqrt(dx * dx + dz * dz)
					for k = 0, 0.75, 0.25 do
						local x, z = p[1] + dx * k, p[3] + dz * k
						for _, c in arc do
							local across = side * ((c[1] - x) * -dz + (c[2] - z) * dx) / long
							local along = ((c[1] - x) * dx + (c[2] - z) * dz) / long
							if math.abs(along) < 3 then
								least = math.min(least, across)
							end
						end
					end
				end
				-- Staying off the corner and being drivable count alike; the plain shape wins where both are met
				local score = math.min(radius(points) / GENTLE, 1)
					+ math.clamp(least / CLEAR, -1, 1)
					- 0.02 * (math.abs(first - 0.4) + math.abs(last - 0.4))
				if score > most then
					into, out, most = first, last, score
				end
			end
		end
		return curve(a, sa, b, sb, leg, into, out)
	end
	local function find(road: string, way: number, index: number): Lane
		for _, lane in lanes do
			if lane.road == road and lane.way == way and lane.index == index then
				return lane
			end
		end
		error("no lane on " .. road)
	end
	for _, leg in legs do
		local r, major, s = leg.road, leg.major, leg.tie.s
		local ramp = Roads.part(r, 0).class == "ramp"
		local away, toward = if leg.start then 1 else -1, if leg.start then -1 else 1
		local mouth = if leg.start then 0 else r.len
		local inner = lanesOf(Roads.part(r, mouth).class)
		for way = 1, -1, -2 do
			-- A right turn stays on the near side of the other road; a left turn crosses it
			local near = leg.tie.side == way
			if not ramp or leg.start then
				link(mark(major.id, way, s), mark(r.id, away, mouth), if near then 4 else 6)
				local a, b = find(major.id, way, 1), find(r.id, away, if near then inner else 1)
				local exit, enter =
					s - way * (leg.radius + 22), if leg.start then leg.trim else r.len - leg.trim
				table.insert(turns, {
					from = a.id,
					to = b.id,
					kind = if near then "right" else "left",
					exit = exit,
					enter = enter,
					control = if near then "free" else "yield",
					points = tight(
						a,
						exit,
						b,
						enter,
						leg,
						if near then leg.right else leg.left,
						if near then 1 else -1
					),
				})
			end
			if not ramp or not leg.start then
				link(mark(r.id, toward, mouth), mark(major.id, way, s), if near then 6 else 9)
				local a, b = find(r.id, toward, if near then inner else 1), find(major.id, way, 1)
				local exit, enter =
					if leg.start then leg.stop else r.len - leg.stop, s + way * (leg.radius + 22)
				table.insert(turns, {
					from = a.id,
					to = b.id,
					kind = if near then "right" else "left",
					exit = exit,
					enter = enter,
					control = r.control,
					points = tight(
						a,
						exit,
						b,
						enter,
						leg,
						if near then leg.left else leg.right,
						if near then 1 else -1
					),
				})
			end
		end
	end
	for _, r in data.roads :: { Roads.Road } do
		for _, tie in { r.first :: Roads.Tie, r.last :: Roads.Tie } do
			if tie.kind == "merge" then
				local way = tie.side
				local outer = find(tie.road.id, way, 2)
				local ramp = find(r.id, 1, 1)
				if tie == r.first then
					link(mark(tie.road.id, way, tie.s), mark(r.id, 1, 0), 1)
					table.insert(turns, {
						from = outer.id,
						to = ramp.id,
						kind = "exit",
						exit = tie.s,
						enter = 200,
						control = "free",
						points = curve(outer, tie.s, ramp, 200),
					})
				else
					link(mark(r.id, 1, r.len), mark(tie.road.id, way, tie.s), 2)
					table.insert(turns, {
						from = ramp.id,
						to = outer.id,
						kind = "merge",
						exit = r.len - 200,
						enter = tie.s,
						control = "yield",
						points = curve(ramp, r.len - 200, outer, tie.s),
					})
				end
			end
		end
	end
	for _, site in data.sites do
		for way = 1, -1, -2 do
			-- A plot with a driveway can be entered from both ways; a kerb or pull-off only from its own side
			if #site.drives > 0 or site.side == way then
				local at = mark(site.road.id, way, site.s)
				link(at, "@" .. site.id, 5)
				link("@" .. site.id, at, 5)
			end
		end
	end
	for id, list in stops do
		local road, way = string.match(id, "^(.-)|(.+)$")
		local r, w = byId[road :: string], tonumber(way) :: number
		table.sort(list)
		for i = 2, #list do
			if list[i] ~= list[i - 1] then
				local limit = Roads.part(r, (list[i] + list[i - 1]) / 2).limit
				local cost = (list[i] - list[i - 1]) / (limit * Classes.MPH)
				if w == 1 then
					link(key(r.id, 1, list[i - 1]), key(r.id, 1, list[i]), cost)
				else
					link(key(r.id, -1, list[i]), key(r.id, -1, list[i - 1]), cost)
				end
			end
		end
	end
	return { lanes = lanes, turns = turns, edges = edges, offset = offset, point = point }
end

-- Seconds at the limit from one place to every other, and the step before each on the way.
function Lanes.from(net: Net, site: string): ({ [string]: number }, { [string]: string })
	local start = "@" .. site
	local time, back = { [start] = 0 } :: { [string]: number }, {} :: { [string]: string }
	local heap: { { any } } = { { 0, start } }
	local done: { [string]: boolean } = {}
	while #heap > 0 do
		-- Take the smallest off the heap
		local top = heap[1]
		local last = table.remove(heap) :: { any }
		if #heap > 0 then
			local i = 1
			while true do
				local c = i * 2
				if c > #heap then
					break
				end
				if c < #heap and heap[c + 1][1] < heap[c][1] then
					c += 1
				end
				if last[1] <= heap[c][1] then
					break
				end
				heap[i] = heap[c]
				i = c
			end
			heap[i] = last
		end
		local here = top[2] :: string
		if not done[here] then
			done[here] = true
			-- Places are ends, not short cuts
			if here == start or string.sub(here, 1, 1) ~= "@" then
				for _, e in (net.edges[here] or {}) :: { Edge } do
					local t = top[1] + e.cost
					if t < (time[e.to] or 1e18) then
						time[e.to] = t
						back[e.to] = here
						table.insert(heap, { t, e.to })
						local i = #heap
						while i > 1 and heap[i // 2][1] > heap[i][1] do
							heap[i], heap[i // 2] = heap[i // 2], heap[i]
							i //= 2
						end
					end
				end
			end
		end
	end
	return time, back
end

-- Seconds and distance in studs from one place to another, or nil.
function Lanes.route(net: Net, a: string, b: string): (number?, number)
	local time, back = Lanes.from(net, a)
	local far, here = 0, "@" .. b
	while back[here] do
		local prev = back[here]
		local r1, w1, s1 = string.match(here, "^(.-)|(.-)|(.-)$")
		local r2, w2, s2 = string.match(prev, "^(.-)|(.-)|(.-)$")
		if r1 and r1 == r2 and w1 == w2 then
			far += math.abs((tonumber(s1) :: number) - (tonumber(s2) :: number))
		end
		here = prev
	end
	return time["@" .. b], far
end

return Lanes
