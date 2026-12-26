--!strict
-- Trees, walls, fences, wires, mailboxes, pipes and rails: where each thing goes. The same every time.
local Junctions = require(script.Parent.Junctions)
local Land = require(script.Parent.Land)
local Rng = require(script.Parent.Rng)
local Roads = require(script.Parent.Roads)
local Sites = require(script.Parent.Sites)
local Terrain = require(script.Parent.Terrain)

local Scenery = {}

export type Thing =
	{ kind: string, x: number, z: number, tall: number, turn: number, near: boolean } -- near: close enough to a road to need detail
export type Line = { kind: string, points: { { number } } } -- x, z of each point
export type Pole = { x: number, z: number, hx: number, hz: number, line: string, lamp: boolean }
export type Pipe = { x: number, z: number, hx: number, hz: number, len: number, r: number }
export type Rail = { road: string, side: number, a: number, b: number }
export type Box = { x: number, z: number, hx: number, hz: number, lean: number, site: string }
export type All = {
	trees: { Thing },
	bushes: { Thing },
	rocks: { Thing },
	bales: { Thing },
	lines: { Line },
	poles: { Pole },
	lamps: { Pole },
	mailboxes: { Box },
	culverts: { Pipe },
	rails: { Rail },
	fields: { { use: string, x: number, z: number, corners: { { number } } } },
	structures: {
		{
			kind: string,
			x: number,
			y: number,
			z: number,
			hx: number,
			hz: number,
			w: number,
			h: number,
			d: number,
		}
	},
}

function Scenery.build(data: any): All
	local model: Terrain.Model = data.model
	local byId: { [string]: Roads.Road } = data.byId
	local zones: { Junctions.Zone } = data.zones

	-- Smallest distance past the edge of any road or driveway, and the distance to the nearest public road.
	local function room(x: number, z: number): (number, number)
		local gap, road = 1e9, 1e9
		for _, hit in Roads.near(model.index, x, z) do
			local d = Terrain.past(hit)
			gap = math.min(gap, d)
			if not hit.road.drive then
				road = math.min(road, d)
			end
		end
		return gap, road
	end
	local function plot(x: number, z: number, margin: number): Sites.Site?
		for _, site in (model.sites[(x // 64) * 8192 + z // 64] or {}) :: { any } do
			local u, v = Sites.locate(site, x, z)
			if
				u > site.u0 - margin
				and u < site.u1 + margin
				and v > -2
				and v < site.v1 + margin
			then
				return site
			end
		end
		return nil
	end
	local function wet(x: number, z: number): boolean
		return Land.riverDist(x, z) < 62 or Land.lakeDist(x, z) < 9 or Land.brook(x, z) < 11
	end
	local function free(x: number, z: number, gap: number, view: number): boolean
		return not wet(x, z)
			and room(x, z) > gap
			and not plot(x, z, 3)
			and not Junctions.inZone(zones, x, z, view)
	end

	local all: All = {
		trees = {},
		bushes = {},
		rocks = {},
		bales = {},
		lines = {},
		poles = {},
		lamps = {},
		mailboxes = {},
		culverts = {},
		rails = {},
		fields = {},
		structures = {},
	}
	local EDGE = 3960

	local function species(x: number, z: number, pick: number): string
		local cool = math.noise(x / 420, z / 420, 12.5) + (Land.ground(x, z) - 190) / 500 -- evergreens on high, cool ground
		if pick < 0.22 + cool * 0.7 then
			return if pick < 0.12 then "pine" else "hemlock"
		elseif pick < 0.62 then
			return "sugar_maple"
		elseif pick < 0.84 then
			return "oak"
		end
		return "birch"
	end
	local TALL = { pine = 74, hemlock = 62, sugar_maple = 58, oak = 60, birch = 48, red_cedar = 22 }
	local function tree(kind: string, x: number, z: number, size: number, road: number)
		table.insert(all.trees, {
			kind = kind,
			x = x,
			z = z,
			tall = TALL[kind] * size,
			turn = Rng.hash(x // 1, z // 1, 9) * 6.28,
			near = road < 110,
		})
	end

	-- Woods: thick beside the roads, thinner out of sight
	local STEP = 34
	for i = -EDGE // STEP, EDGE // STEP do
		for j = -EDGE // STEP, EDGE // STEP do
			local a, b, c = Rng.hash(i, j, 1), Rng.hash(i, j, 2), Rng.hash(i, j, 3)
			local x, z = (i + 0.15 + 0.7 * a) * STEP, (j + 0.15 + 0.7 * b) * STEP
			local use = Land.useAt(x, z)
			local river = Land.riverDist(x, z)
			local want = if use == "woods"
				then 0.9
				elseif use == "brush" then 0.24
				elseif river < 112 then 0.6
				elseif use == "pasture" then 0.014
				elseif use == "hay" then 0.004
				else 0
			if want > 0 and c < want then
				local gap, road = room(x, z)
				if road > 122 then
					-- Out of reach of the lookup: measure roughly by how far the next road is
					want *= if gap > 1e8 then 0.17 else 0.8
				end
				if
					c < want
					and gap > 9
					and not wet(x, z)
					and not plot(x, z, 7)
					and not Junctions.inZone(zones, x, z, 6)
				then
					tree(
						if use == "brush" and a < 0.6
							then "red_cedar"
							else species(x, z, Rng.hash(i, j, 4)),
						x,
						z,
						0.72 + 0.5 * Rng.hash(i, j, 5),
						road
					)
				end
			end
		end
	end

	-- Edges between fields: old stone walls, hedgerows, wire fences
	for i = -10, 10 do
		for j = -13, 13 do
			for way = 1, 2 do
				local ax, az = Land.corner(i, j)
				local bx, bz =
					Land.corner(if way == 1 then i + 1 else i, if way == 1 then j else j + 1)
				local one = Land.use(i, j)
				local two = if way == 1 then Land.use(i, j - 1) else Land.use(i - 1, j)
				local pick = Rng.hash(i * 2 + way, j, 31)
				local kind: string? = nil
				if one ~= "village" and two ~= "village" then
					local woods = (if one == "woods" then 1 else 0)
						+ (if two == "woods" then 1 else 0)
					if woods == 2 then
						kind = if pick < 0.3 then "wall" else nil
					elseif woods == 1 then
						kind = if pick < 0.6 then "wall" else nil
					elseif one == "pasture" or two == "pasture" then
						kind = if pick < 0.35 then "wall" else "fence"
					else
						kind = if pick < 0.65 then "hedge" elseif pick < 0.85 then "wall" else nil
					end
				end
				if kind then
					local len = math.sqrt((bx - ax) ^ 2 + (bz - az) ^ 2)
					local steps = math.max(2, math.round(len / 15))
					local run: { { number } } = {}
					local function finish()
						if #run >= 4 and kind ~= "hedge" then
							table.insert(all.lines, { kind = kind :: string, points = run })
						end
						run = {}
					end
					for k = 0, steps do
						local f = k / steps
						local x = ax + (bx - ax) * f + 5 * math.noise(f * 3, i + 0.5, j * 1.7)
						local z = az + (bz - az) * f + 5 * math.noise(f * 3, j + 0.5, i * 1.3)
						local gap, road = room(x, z)
						if
							math.max(math.abs(x), math.abs(z)) < 3650
							and gap > 11
							and not wet(x, z)
							and not plot(x, z, 3)
							and not Junctions.inZone(zones, x, z, 3)
						then
							if kind == "hedge" then
								local c = Rng.hash(k, i * 64 + j, 32 + way)
								if c < 0.36 then
									tree(
										if c < 0.12
											then "red_cedar"
											elseif c < 0.26 then "sugar_maple"
											else "oak",
										x,
										z,
										0.6 + c,
										road
									)
								else
									table.insert(all.bushes, {
										kind = "hedge",
										x = x,
										z = z,
										tall = 5 + 6 * c,
										turn = c * 60,
										near = road < 110,
									})
								end
							elseif gap < 1e8 or kind == "wall" and pick < 0.2 then
								-- Walls and fences too far off to see are left out
								table.insert(run, { x, z })
							else
								finish()
							end
						else
							finish()
						end
					end
					finish()
				end
			end
		end
	end

	-- Roadside: weeds and sumac on the banks, pasture fences, ledge in the deep cuts
	for n, r in data.roads :: { Roads.Road } do
		local rng = Rng.new(500 + n)
		local class = Roads.part(r, 0).class
		for side = 1, -1, -2 do
			local rims = if side > 0 then r.rr else r.rl
			local fence: { { number } } = {}
			local function finish()
				if #fence >= 5 then
					table.insert(all.lines, { kind = "fence", points = fence })
				end
				fence = {}
			end
			for s = 20, r.len - 20, 15 do
				local walk = Roads.class(r, s).walk > 0
				local rim = Roads.read(r, rims, s)
				if not walk and not Terrain.onSpan(r, s) then
					if rng:next() < 0.55 then
						local x, z =
							Roads.point(r, s + rng:next(-7, 7), side * (rim + rng:next(9, 30)))
						if free(x, z, 7, 3) then
							local c = rng:next()
							table.insert(all.bushes, {
								kind = if c < 0.5
									then "goldenrod"
									elseif c < 0.75 then "sumac"
									else "bush",
								x = x,
								z = z,
								tall = if c < 0.5 then rng:next(2.4, 4.2) else rng:next(4, 9),
								turn = rng:next(0, 6.28),
								near = true,
							})
						end
					end
					local fx, fz = Roads.point(r, s, side * (rim + 17))
					local bx, bz = Roads.point(r, s, side * (rim + 50))
					if
						class ~= "ramp"
						and class ~= "highway"
						and Land.useAt(bx, bz) == "pasture"
						and free(fx, fz, 13, 3)
					then
						table.insert(fence, { fx, fz })
					else
						finish()
					end
					-- Rock shows where the road was cut through a hill
					local cx, cz = Roads.point(r, s, side * (rim + 17))
					if
						Land.natural(cx, cz) - Roads.read(r, r.y, s) > 9
						and rng:next() < 0.6
						and free(cx, cz, 9, 3)
					then
						table.insert(all.rocks, {
							kind = "ledge",
							x = cx,
							z = cz,
							tall = rng:next(4, 9),
							turn = math.atan2(
								r.hz[math.min(r.n, 1 + math.round(s / r.ds))],
								r.hx[math.min(r.n, 1 + math.round(s / r.ds))]
							),
							near = true,
						})
					end
				else
					finish()
				end
				-- Street maples in town
				if
					walk
					and class ~= "main"
					and s % 75 < 15
					and Roads.part(r, s).class == "street"
				then
					local x, z = Roads.point(r, s, side * (rim + 7))
					local site = plot(x, z, 0)
					local ok = room(x, z) > 4
						and not wet(x, z)
						and not Junctions.inZone(zones, x, z, 3)
					if ok and site then
						for _, b in site.buildings do
							ok = ok
								and (b.x - x) ^ 2 + (b.z - z) ^ 2 > (math.max(b.w, b.d) / 2 + 9) ^ 2
						end
					end
					if ok and rng:next() < 0.75 then
						tree("sugar_maple", x, z, rng:next(0.7, 1.05), 0)
					end
				end
			end
			finish()
		end
	end

	-- Yards: a couple of big maples round each old house, bales in the hay
	for n, site in data.sites :: { Sites.Site } do
		if site.serves == "home" or site.serves == "farm" or site.kind == "church" then
			for k = 1, 5 do
				local u = site.u0 + 4 + (site.u1 - site.u0 - 8) * Rng.hash(n, k, 61)
				local v = 8 + (site.v1 - 12) * Rng.hash(n, k, 62)
				local x, z = Sites.at(site, u, v)
				local ok = room(x, z) > 7 and not wet(x, z) and not Junctions.inZone(zones, x, z, 4)
				for _, b in site.buildings do
					local across, deep =
						math.abs((x - b.x) * -b.fz + (z - b.z) * b.fx),
						math.abs((x - b.x) * b.fx + (z - b.z) * b.fz)
					ok = ok and (across > b.w / 2 + 8 or deep > b.d / 2 + 8)
				end
				for _, pad in site.pads do
					ok = ok
						and not (
							u > pad.u0 - 5
							and u < pad.u1 + 5
							and v > pad.v0 - 5
							and v < pad.v1 + 5
						)
				end
				for _, t in site.spots do
					ok = ok and (t.x - x) ^ 2 + (t.z - z) ^ 2 > 400
				end
				if ok then
					tree(
						if k == 1 then "oak" elseif k == 5 then "pine" else "sugar_maple",
						x,
						z,
						0.6 + 0.45 * Rng.hash(n, k, 63),
						0
					)
				end
			end
		end
	end
	for i = -9, 9 do
		for j = -12, 12 do
			local use = Land.use(i, j)
			local corners = {}
			for k, c in { { 0, 0 }, { 1, 0 }, { 1, 1 }, { 0, 1 } } do
				local x, z = Land.corner(i + c[1], j + c[2])
				corners[k] = { x, z }
			end
			local mx, mz = (corners[1][1] + corners[3][1]) / 2, (corners[1][2] + corners[3][2]) / 2
			if
				use ~= "woods"
				and use ~= "village"
				and math.max(math.abs(mx), math.abs(mz)) < 3600
			then
				table.insert(all.fields, { use = use, x = mx, z = mz, corners = corners })
				if use == "hay" and Rng.hash(i, j, 71) < 0.4 then
					for k = 1, 9 do
						local x, z =
							mx + (k % 3 - 1) * 95 + 40 * Rng.hash(k, i * 64 + j, 72),
							mz + (k // 3 - 1.4) * 80 + 30 * Rng.hash(k, i * 64 + j, 73)
						if Land.useAt(x, z) == "hay" and free(x, z, 14, 4) then
							local _, road = room(x, z)
							table.insert(all.bales, {
								kind = "bale",
								x = x,
								z = z,
								tall = 5.4,
								turn = 0.6 * Rng.hash(k, i, 74),
								near = road < 110,
							})
						end
					end
				end
			end
		end
	end

	-- Power poles down one side, and lamps on Main Street
	for _, item in
		{
			{ "r412", -1 },
			{ "cr14", 1 },
			{ "cr9", -1 },
			{ "cr23", 1 },
			{ "church_st", 1 },
			{ "camp", -1 },
			{ "pit", 1 },
			{ "sugarbush", 1 },
		} :: { { any } }
	do
		local r, side = byId[item[1] :: string], item[2] :: number
		local s = 70
		while s < r.len - 40 do
			local placed = false
			for _, shift in { 0, 12, -12, 24, -24, 36, 50, 64 } do
				local at = s + shift
				if at < r.len - 20 and at > 20 then
					local walk = Roads.class(r, at).walk > 0
					local o = side
						* (
							if walk
								then Roads.read(r, if side > 0 then r.pr else r.pl, at) + 2.4
								else Roads.read(r, if side > 0 then r.rr else r.rl, at) + 9
						)
					local x, z = Roads.point(r, at, o)
					local ok = not Terrain.onSpan(r, at)
						and not wet(x, z)
						and not Junctions.inZone(zones, x, z, 1.5)
					for _, hit in Roads.near(model.index, x, z) do
						if hit.road == r then
							ok = ok
								and hit.d
									> Roads.read(r, if side > 0 then r.pr else r.pl, hit.s) + 2
						else
							ok = ok and Terrain.past(hit) > 2.5
						end
					end
					for _, site in data.sites :: { Sites.Site } do
						for _, b in site.buildings do
							ok = ok
								and (b.x - x) ^ 2 + (b.z - z) ^ 2 > (math.min(b.w, b.d) / 2 + 4) ^ 2
						end
					end
					if ok then
						local _, _, hx, hz = Roads.at(r, at)
						table.insert(
							all.poles,
							{ x = x, z = z, hx = hx, hz = hz, line = r.id, lamp = walk }
						)
						s = at + 138
						placed = true
						break
					end
				end
			end
			if not placed then
				s += 60
			end
		end
	end
	local main = byId.r412
	for s = main.parts[3].s + 20, main.parts[4].s - 20, 88 do
		for side = 1, -1, -2 do
			local x, z = Roads.point(main, s, side * (Roads.read(main, main.pr, s) + 1.8))
			local ok = not Junctions.inZone(zones, x, z, 1)
			for _, hit in Roads.near(model.index, x, z) do
				ok = ok and (hit.road == main or Terrain.past(hit) > 2)
			end
			if ok then
				local _, _, hx, hz = Roads.at(main, s)
				table.insert(
					all.lamps,
					{ x = x, z = z, hx = -hz * -side, hz = hx * -side, line = "main", lamp = true }
				)
			end
		end
	end

	-- Mailboxes at country driveways, and a pipe under each driveway to carry the ditch
	for n, leg in data.mouths :: { Junctions.Leg } do
		local r, major = leg.road, leg.major
		local side, s = leg.tie.side, leg.tie.s
		local class = Roads.class(major, s)
		local rim = Roads.read(major, if side > 0 then major.rr else major.rl, s)
		if class.ditch > 0 then
			local x, z = Roads.point(major, s, side * (rim + 8))
			local _, _, hx, hz = Roads.at(major, s)
			table.insert(
				all.culverts,
				{ x = x, z = z, hx = hx, hz = hz, len = r.line[1] * 2 + 12, r = 0.9 }
			)
			if string.match(r.drive or "", "^home_") or string.match(r.drive or "", "^farm_") then
				local at = leg.hi + 5
				local mx, mz = Roads.point(
					major,
					at,
					side * (Roads.read(major, if side > 0 then major.rr else major.rl, at) + 1.6)
				)
				if room(mx, mz) > 1 and not Junctions.inZone(zones, mx, mz, 1) then
					table.insert(all.mailboxes, {
						x = mx,
						z = mz,
						hx = -hz * -side,
						hz = hx * -side,
						lean = (Rng.hash(n, 1, 81) - 0.4) * 0.28,
						site = r.drive or "",
					})
				end
			end
		end
	end
	-- Bigger pipes where a road crosses the brook
	for _, r in data.roads :: { Roads.Road } do
		local best, at = 1e9, 0
		for i = 1, r.n do
			local d = Land.brook(r.x[i], r.z[i])
			if d < best then
				best, at = d, (i - 1) * r.ds
			end
		end
		if best < 5 then
			local x, z, hx, hz = Roads.at(r, at)
			table.insert(
				all.culverts,
				{ x = x, z = z, hx = -hz, hz = hx, len = 2 * Roads.read(r, r.rr, at) + 34, r = 3.2 }
			)
		end
	end

	-- Guide rails where the bank drops away or water is close
	for _, r in data.roads :: { Roads.Road } do
		local class = Roads.part(r, 0).class
		if class ~= "lane" then
			for side = 1, -1, -2 do
				local from: number? = nil
				local last = 0
				local ways: { { s: number, half: number } } = {}
				-- Not into the junctions at its own ends, nor across a road that joins it on this side
				local first, final = 4, r.len - 4
				for _, leg in data.legs :: { Junctions.Leg } do
					if leg.road == r and leg.start then
						first = math.max(first, leg.trim + 4)
					elseif leg.road == r then
						final = math.min(final, r.len - leg.trim - 4)
					elseif leg.major == r and leg.tie.side == side then
						table.insert(
							ways,
							{ s = (leg.lo + leg.hi) / 2, half = (leg.hi - leg.lo) / 2 + 4 }
						)
					end
				end
				for _, site in data.sites :: { any } do
					for _, d in if site.road == r then site.drives else {} do
						local x, z = Sites.at(site, d.u, 0)
						local at, o = Roads.project(r, x, z)
						if o * side > 0 then
							table.insert(ways, { s = at, half = d.half + 8 })
						end
					end
				end
				local function finish()
					if from and last - from > 70 then
						local a, b = math.max(first, from - 24), math.min(final, last + 24)
						-- The run-out at each end stops short of driveways
						for _, way in ways do
							if way.s > (a + b) / 2 then
								b = math.min(b, way.s - way.half)
							else
								a = math.max(a, way.s + way.half)
							end
						end
						if b - a > 40 then
							table.insert(all.rails, { road = r.id, side = side, a = a, b = b })
						end
					end
					from = nil
				end
				for s = 8, r.len - 8, 8 do
					local edge = Roads.read(r, if side > 0 then r.rr else r.rl, s)
					local pave = Roads.read(r, if side > 0 then r.pr else r.pl, s)
					local x, z = Roads.point(r, s, side * (edge + 24))
					local need = false
					if
						Roads.class(r, s).walk == 0
						and not Terrain.onSpan(r, s)
						and edge > pave + 2
						and edge < pave + 9
					then
						need = Terrain.height(model, x, z) < Roads.read(r, r.y, s) - 8.5
						for _, span in r.spans do
							need = need or s > span.a - 110 and s < span.b + 110
						end
					end
					if need then
						for _, hit in
							Roads.near(
								model.index,
								(Roads.point(r, s, side * (edge - 1))),
								(select(2, Roads.point(r, s, side * (edge - 1))))
							)
						do
							if
								hit.road ~= r
								and hit.d
									< Roads.read(
										hit.road,
										if hit.o >= 0 then hit.road.rr else hit.road.rl,
										hit.s
									) + 14
							then
								need = false -- leave junctions and driveways open
							end
						end
						for _, leg in data.legs :: { Junctions.Leg } do
							if
								leg.major == r
								and leg.tie.side == side
								and s > leg.lo - 30
								and s < leg.hi + 30
							then
								need = false
							end
						end
					end
					if need then
						from = from or s
						last = s
					elseif from and s - last > 40 then
						finish()
					elseif from then
						-- A short gap in the drop is bridged, a junction is not
						local x2, z2 = Roads.point(r, s, side * (edge + 3))
						for _, hit in Roads.near(model.index, x2, z2) do
							if hit.road ~= r and Terrain.past(hit) < 16 then
								finish()
								break
							end
						end
					end
				end
				finish()
			end
		end
	end

	-- The mill dam in town, and the bridges
	local dx = Land.riverX(Land.DAM)
	local lean = (Land.riverX(Land.DAM + 16) - Land.riverX(Land.DAM - 16)) / 32
	local size = math.sqrt(1 + lean * lean)
	table.insert(all.structures, {
		kind = "dam",
		x = dx,
		y = Land.riverLevel(Land.DAM - 1) - 0.4,
		z = Land.DAM,
		hx = lean / size,
		hz = 1 / size,
		w = 128,
		h = 26,
		d = 7,
	})
	for _, r in data.roads :: { Roads.Road } do
		for _, span in r.spans do
			local x, z, hx, hz, y = Roads.at(r, (span.a + span.b) / 2)
			table.insert(all.structures, {
				kind = "bridge_" .. span.kind,
				x = x,
				y = y,
				z = z,
				hx = hx,
				hz = hz,
				w = Roads.read(r, r.rr, span.a) * 2,
				h = 24,
				d = span.b - span.a,
			})
		end
	end
	return all
end

-- Cuts back whatever grows in front of a sign, as the road crew would.
function Scenery.trim(all: any, signs: { any }): any
	local cells: { [number]: { any } } = {}
	for _, sign in signs do
		-- Points on the way from the sign towards the driver who reads it
		for d = -4, 92, 16 do
			local x, z = sign.x + sign.fx * d, sign.z + sign.fz * d
			for i = (x - 12) // 32, (x + 12) // 32 do
				for j = (z - 12) // 32, (z + 12) // 32 do
					local key = i * 8192 + j
					cells[key] = cells[key] or {}
					table.insert(cells[key], { x, z })
				end
			end
		end
	end
	for _, name in { "trees", "bushes" } do
		local keep = {}
		for _, item in all[name] do
			local open = true
			for _, p in (cells[(item.x // 32) * 8192 + item.z // 32] or {}) :: { any } do
				local gap = if name == "trees" then 11 else 5
				open = open and (item.x - p[1]) ^ 2 + (item.z - p[2]) ^ 2 > gap * gap
			end
			if open then
				table.insert(keep, item)
			end
		end
		all[name] = keep
	end
	return all
end

return Scenery
