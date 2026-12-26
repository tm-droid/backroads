--!strict
-- Road signs, signals and street names: what each says, where it stands and which way it faces.
local Classes = require(script.Parent.Classes)
local Junctions = require(script.Parent.Junctions)
local Roads = require(script.Parent.Roads)
local Scenery = require(script.Parent.Scenery)
local Terrain = require(script.Parent.Terrain)

local Signs = {}

-- fx, fz: the way the face points, towards the driver who reads it. `size` is width and height of the plate in studs.
export type Sign = {
	id: string,
	kind: string,
	text: string,
	x: number,
	y: number,
	z: number,
	fx: number,
	fz: number,
	w: number,
	h: number,
	up: number,
	road: string,
	s: number,
	way: number,
}

-- Plate width and height, and height of the plate's middle above the ground
local SIZE: { [string]: { number } } = {
	stop = { 2.7, 2.7, 8.5 },
	yield = { 3.2, 2.8, 8.5 },
	speed = { 2.2, 2.7, 8.5 },
	route = { 2.2, 2.2, 8.5 },
	warning = { 2.8, 2.8, 8.5 },
	school = { 3.2, 3.2, 8.5 },
	chevron = { 1.6, 2.2, 6.5 },
	street = { 3.6, 0.9, 10.5 },
	guide = { 9, 3.4, 9 },
	exit = { 14, 8, 15 },
	oneway = { 3.2, 1.1, 8 },
	donotenter = { 2.7, 2.7, 8.5 },
	welcome = { 11, 6, 6 },
	closed = { 12, 4.6, 4.5 },
	signal = { 1.3, 3.8, 19 },
	marker = { 0.8, 2.8, 5 },
	place = { 5, 2, 8 },
}

-- Signs a driver has to read, which are never crowded together
local SPACED = {
	speed = true,
	route = true,
	warning = true,
	guide = true,
	welcome = true,
	place = true,
}
-- Where to try when the first spot is taken
local NEAR = { 0, -12, 12, -24, 24, -40, 40, -60, 60 }
local FAR = { 0, -30, 30, -60, 60, -100, 100, -150, 150, -200 }

-- `poles`: things already standing that a sign must not hide behind.
function Signs.build(data: any, poles: { Scenery.Pole }): { Sign }
	local model: Terrain.Model = data.model
	local byId: { [string]: Roads.Road } = data.byId
	local list: { Sign } = {}

	local function clear(x: number, z: number, own: Roads.Road, room: number): boolean
		for _, hit in Roads.near(model.index, x, z) do
			local gap = if hit.road == own then -2.6 else 0.8
			if
				Terrain.past(hit) < gap
				and not (
					hit.road == own
					and hit.d
						> Roads.read(own, if hit.o >= 0 then own.pr else own.pl, hit.s) + 1.4
				)
			then
				return false
			end
		end
		for _, other in list do
			if (other.x - x) ^ 2 + (other.z - z) ^ 2 < 16 then
				return false
			end
		end
		for _, pole in poles do
			if (pole.x - x) ^ 2 + (pole.z - z) ^ 2 < room * room then
				return false
			end
		end
		return true
	end
	-- One thing to read at a time: is another sign for this driver too close along the road?
	local function crowded(r: Roads.Road, s: number, way: number): boolean
		for _, other in list do
			if
				other.road == r.id
				and other.way == way
				and SPACED[other.kind]
				and math.abs(other.s - s) < 190
			then
				return true
			end
		end
		return false
	end
	-- Stands a sign on the right of the traffic going `way`, moving it along a little if something is there.
	local function post(
		r: Roads.Road,
		s: number,
		way: number,
		kind: string,
		text: string,
		left: boolean?
	): boolean
		local size = SIZE[kind]
		for _, shift in (if SPACED[kind] then FAR else NEAR) :: { number } do
			local at = s + shift * way
			if at > 4 and at < r.len - 4 then
				local side = if left then -way else way
				local walk = Roads.class(r, at).walk > 0
				local pave, rim =
					Roads.read(r, if side > 0 then r.pr else r.pl, at),
					Roads.read(r, if side > 0 then r.rr else r.rl, at)
				local o = if walk then pave + 2.4 else math.max(rim, pave + 3) + 2 + size[1] * 0.25
				local x, z = Roads.point(r, at, side * o)
				if
					clear(x, z, r, if SPACED[kind] then 18 else 5)
					and not Terrain.onSpan(r, at)
					and not (SPACED[kind] and crowded(r, at, way))
					and (kind ~= "speed" or text == tostring(Roads.part(r, at).limit))
				then
					local _, _, hx, hz = Roads.at(r, at)
					table.insert(list, {
						id = ("sign_%s_%d"):format(r.id, #list + 1),
						kind = kind :: string,
						text = text,
						x = x,
						y = Terrain.height(model, x, z),
						z = z,
						fx = -hx * way,
						fz = -hz * way,
						w = size[1],
						h = size[2],
						up = size[3],
						road = r.id,
						s = at,
						way = way,
					})
					return true
				end
			end
		end
		return false
	end

	local main, bypass, west, east, north = byId.r412, byId.bypass, byId.cr14, byId.cr9, byId.cr23
	-- The big ones first, so the rest keep clear of them
	post(main, main.parts[2].s - 120, 1, "welcome", "Welcome to Pell Falls, settled 1791")
	post(main, main.parts[5].s + 120, -1, "welcome", "Welcome to Pell Falls, settled 1791")
	post(west, west.parts[2].s + 90, -1, "welcome", "Welcome to Pell Falls, settled 1791")
	post(north, 1500, 1, "welcome", "Dyer Corners")
	-- The bypass
	post(bypass, 560, 1, "exit", "EXIT 2  Mill Street  Pell Falls  1/4 MILE")
	post(bypass, bypass.len - 560, -1, "exit", "EXIT 2  Mill Street  Pell Falls  1/4 MILE")
	for _, id in { "ramp_sb_off", "ramp_nb_off" } do
		local tie = byId[id].first :: Roads.Tie
		post(bypass, tie.s - tie.side * 40, tie.side, "exit", "EXIT 2  Mill Street  Pell Falls")
	end
	for _, leg in data.legs :: { Junctions.Leg } do
		if leg.road.id == "bypass" then
			for way = 1, -1, -2 do
				post(main, leg.tie.s - way * 620, way, "guide", "412 Bypass  TRUCKS")
			end
		end
	end
	for _, leg in data.legs :: { Junctions.Leg } do
		local r, major = leg.road, leg.major
		local class = Roads.part(r, if leg.start then 0 else r.len).class
		local toward = if leg.start then -1 else 1
		local function along(t: number): number
			return if leg.start then t else r.len - t
		end
		local arrives = class ~= "ramp" or not leg.start
		local name = Roads.part(r, along(leg.trim + 20)).name
		if arrives then
			if leg.road.control == "signal" then
				for _, s in { leg.tie.s - 46, leg.tie.s + 46 } do
					post(major, s, if s > leg.tie.s then 1 else -1, "signal", "", false)
				end
				post(r, along(leg.stop + 2), toward, "signal", "")
				post(r, along(leg.stop + 420), toward, "warning", "signal ahead")
			else
				post(r, along(leg.stop + 1), toward, "stop", "STOP")
				if Roads.part(r, along(300)).limit >= 45 or class == "ramp" then
					post(r, along(leg.stop + 330), toward, "warning", "stop ahead")
				end
			end
		else
			post(r, along(leg.trim + 14), -toward, "oneway", "ONE WAY")
		end
		if class == "ramp" and arrives then
			-- Seen by anyone who turns the wrong way up the ramp
			post(r, along(leg.trim + 24), -toward, "donotenter", "DO NOT ENTER")
			post(r, along(leg.trim + 130), -toward, "donotenter", "WRONG WAY")
		end
		if class ~= "ramp" then
			post(major, leg.tie.s + 0.5 * (leg.hi - leg.lo) + 8, -1, "street", name)
			local limit = Roads.part(major, leg.tie.s).limit
			if limit >= 40 then
				for way = 1, -1, -2 do
					post(
						major,
						leg.tie.s - way * limit * 8,
						way,
						"warning",
						if leg.tie.side == way then "side road right" else "side road left"
					)
				end
			end
		end
	end

	for _, r in data.roads :: { Roads.Road } do
		local ramp = Roads.part(r, 0).class == "ramp"
		for i, p in r.parts do
			local stop = if r.parts[i + 1] then r.parts[i + 1].s else r.len
			local text = tostring(p.limit)
			for way = 1, -1, -2 do
				if way == 1 or not ramp then
					local first = if way == 1 then p.s + 30 else stop - 30
					-- Not in the mouth of a junction
					local near = if way == 1 then i == 1 and r.first else i == #r.parts and r.last
					if near then
						first += way * 130
					end
					if stop - p.s > 260 then
						post(r, first, way, "speed", text)
						for extra = 1700, stop - p.s - 500, 1700 do
							post(r, first + way * extra, way, "speed", text)
						end
					end
					if i > 1 and way == 1 and p.limit < r.parts[i - 1].limit then
						post(r, p.s - 260, 1, "warning", "speed limit " .. text .. " ahead")
					elseif way == -1 and r.parts[i + 1] and p.limit < r.parts[i + 1].limit then
						post(r, stop + 260, -1, "warning", "speed limit " .. text .. " ahead")
					end
				end
			end
		end
		-- Bends that need care: a yellow diamond ahead of them, arrows round the sharpest
		local i = 1
		while i <= r.n do
			if r.k[i] == 0 then
				i += 1
				continue
			end
			local j = i
			while j < r.n and r.k[j + 1] == r.k[i] do
				j += 1
			end
			local a, b = (i - 1) * r.ds, (j - 1) * r.ds
			local limit = Roads.part(r, (a + b) / 2).limit
			local need = (limit * Classes.MPH) ^ 2 * math.abs(r.k[i]) / Classes.GRAVITY
				- math.abs(r.bank[(i + j) // 2])
			local hard = need / Classes.sideGrip(limit)
			if hard > 0.62 and b - a > 60 and not ramp then
				for way = 1, -1, -2 do
					local right = (r.k[i] > 0) == (way == 1)
					post(
						r,
						if way == 1 then a - limit * 5 else b + limit * 5,
						way,
						"warning",
						if right then "curve right" else "curve left"
					)
				end
				if hard > 0.86 and limit >= 35 then
					local out = if r.k[i] > 0 then -1 else 1
					for s = a + 30, b - 30, 100 do
						-- Outside of the bend, once for each direction
						post(r, s, 1, "chevron", if out < 0 then ">" else "<", out < 0)
						post(r, s + 14, -1, "chevron", if out < 0 then "<" else ">", out > 0)
					end
				end
			end
			i = j + 1
		end
		for _, span in r.spans do
			for way = 1, -1, -2 do
				local s = if way == 1 then span.a - 6 else span.b + 6
				post(r, s, way, "marker", "")
				if span.kind == "covered" then
					post(r, s - way * 60, way, "place", "Clearance 12 ft 6 in")
					post(r, s - way * 240, way, "warning", "narrow bridge")
				elseif span.over == "river" then
					post(r, s - way * 70, way, "place", "Vanner Kill")
				end
			end
		end
		-- Steep hills
		for s = 200, r.len - 200, 700 do
			local grade = (Roads.read(r, r.y, s + 100) - Roads.read(r, r.y, s - 100)) / 200
			if math.abs(grade) > 0.07 and not ramp then
				post(
					r,
					s,
					if grade < 0 then 1 else -1,
					"warning",
					("hill %d%%"):format(math.round(math.abs(grade) * 100))
				)
			end
		end
	end

	-- Route markers
	for s = 500, main.len, 1500 do
		post(main, s, 1, "route", "NORTH 412")
		post(main, s + 200, -1, "route", "SOUTH 412")
	end
	for _, item in { { west, "14" }, { east, "9" }, { north, "23" } } :: { { any } } do
		local r, number = item[1] :: Roads.Road, item[2] :: string
		for s = 900, r.len - 300, 2000 do
			post(r, s, 1, "route", "COUNTY " .. number)
			post(r, s + 160, -1, "route", "COUNTY " .. number)
		end
	end
	-- Things that wander onto roads
	for _, item in
		{
			{ main, 700, "deer" },
			{ main, 6700, "deer" },
			{ west, 3600, "deer" },
			{ west, 5000, "tractor" },
			{ east, 1700, "deer" },
			{ east, 5300, "tractor" },
			{ north, 2900, "tractor" },
			{ byId.pit, 900, "trucks entering" },
		} :: { { any } }
	do
		post(item[1] :: Roads.Road, item[2] :: number, 1, "warning", item[3] :: string)
		post(item[1] :: Roads.Road, (item[2] :: number) + 420, -1, "warning", item[3] :: string)
	end
	-- The school, from both sides of it
	for _, site in data.sites do
		if site.id == "school" then
			post(byId.church_st, site.s - 200, 1, "school", "school")
			post(byId.church_st, site.s + 130, -1, "school", "school")
		end
	end
	-- Both ends of Route 412 stop at the county line, for now
	for _, s in { 90, main.len - 90 } do
		local x, z, hx, hz, y = Roads.at(main, s)
		local way = if s < 1000 then -1 else 1
		local size = SIZE.closed
		table.insert(list, {
			id = "sign_closed_" .. (if way == 1 then "north" else "south"),
			kind = "closed",
			text = "ROAD CLOSED  BRIDGE WORK",
			x = x,
			y = y,
			z = z,
			fx = -hx * way,
			fz = -hz * way,
			w = size[1],
			h = size[2],
			up = size[3],
			road = main.id,
			s = s,
			way = way,
		})
	end
	return list
end

return Signs
