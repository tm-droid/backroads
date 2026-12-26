--!strict
-- Writes the county as files for the Python scripts beside this one. Run: lune run tests/run.luau export <folder>
-- Without `ground` it leaves out the grid of heights, which is only for the map picture and takes most of the time.
local serde = require("@lune/serde")

local function round(n: number): number
	return math.round(n * 1000) / 1000
end

return function(load: (string) -> any, ground: boolean): { [string]: any }
	local base = "./src/shared/County/"
	local County = load(base .. "init.luau")
	local Roads, Junctions, Land, Sites =
		load(base .. "Roads.luau"),
		load(base .. "Junctions.luau"),
		load(base .. "Land.luau"),
		load(base .. "Sites.luau")
	local data = County.load()
	local scenery = County.scenery()

	local roads, index = {}, {}
	for _, list in { data.roads, data.drives } do
		for _, r in list do
			local out: any = {
				id = r.id,
				class = r.parts[1].class,
				drive = r.drive or "",
				surface = r.surface or Roads.class(r, 0).surface,
				ds = r.ds,
				n = r.n,
				parts = {},
				spans = r.spans,
				gaps = {},
				trimA = 0,
				trimB = r.len,
				open = {},
			}
			for _, key in
				{ "x", "z", "hx", "hz", "k", "y", "bank", "line", "med", "pl", "pr", "rl", "rr" }
			do
				local column = table.create(r.n)
				for i, v in r[key] do
					column[i] = math.round(v * 1e5) / 1e5
				end
				out[key] = column
			end
			for i, p in r.parts do
				out.parts[i] = { s = p.s, class = p.class, name = p.name, limit = p.limit }
			end
			table.insert(roads, out)
			index[r.id] = out
		end
	end
	local legs = {}
	for _, list in { data.legs, data.mouths } do
		for _, leg in list do
			local own, major = index[leg.road.id], index[leg.major.id]
			if leg.start then
				own.trimA = leg.trim
			else
				own.trimB = leg.road.len - leg.trim
			end
			table.insert(major.gaps, {
				side = leg.tie.side,
				lo = leg.lo,
				hi = leg.hi,
				drive = leg.road.drive ~= nil,
				lane = own.class == "lane",
			})
			-- Rows of the mouth: first along the other road's edge, then swinging round to run across the leg
			local cols = if leg.road.drive then 4 else 12
			local rows, count = {}, #leg.right
			for k = 1, count + 1 do
				local a, b
				if k <= count then
					a, b = leg.left[k], leg.right[k]
				else
					local lx, lz =
						Junctions.point(leg, leg.trim, -Junctions.half(leg, leg.trim, false))
					local rx, rz =
						Junctions.point(leg, leg.trim, Junctions.half(leg, leg.trim, true))
					a, b = { lx, lz }, { rx, rz }
				end
				local row = {}
				for c = 0, cols do
					local f = c / cols
					local x, z = a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f
					if k == 1 then
						-- Keep the first row on the edge even when that road bends
						local s = Roads.project(leg.major, x, z)
						x, z = Roads.point(leg.major, s, leg.tie.side * leg.edge)
					end
					table.insert(row, { round(x), round(Junctions.height(leg, x, z)), round(z) })
				end
				table.insert(rows, row)
			end
			local bar = {}
			if
				not leg.road.drive
				and not (own.class == "ramp" and leg.start)
				and own.surface == "asphalt"
			then
				-- Stop line across the lane that arrives
				local med = Roads.read(
					leg.road,
					leg.road.med,
					if leg.start then leg.stop else leg.road.len - leg.stop
				)
				local line = Roads.read(
					leg.road,
					leg.road.line,
					if leg.start then leg.stop else leg.road.len - leg.stop
				)
				local from, to = -med - 0.6, -line
				if own.class == "ramp" then
					from, to = line, -line
				end
				for _, q in
					{
						{ leg.stop, from },
						{ leg.stop, to },
						{ leg.stop + 1.9, from },
						{ leg.stop + 1.9, to },
					}
				do
					local x, z = Junctions.point(leg, q[1], q[2])
					table.insert(bar, { round(x), round(Junctions.height(leg, x, z)), round(z) })
				end
			end
			local majorClass = Roads.class(leg.major, leg.tie.s)
			local ownClass = Roads.class(leg.road, if leg.start then 0 else leg.road.len)
			table.insert(legs, {
				road = leg.road.id,
				major = leg.major.id,
				drive = leg.road.drive ~= nil,
				surface = own.surface,
				majorSurface = major.surface,
				start = leg.start,
				rows = rows,
				bar = bar,
				stop = leg.stop,
				edge = leg.edge,
				walk = if majorClass.walk > 0 and ownClass.walk > 0
					then { majorClass.walk, ownClass.walk }
					else { 0, 0 },
				gravel = { math.max(majorClass.gravel, 0.6), math.max(ownClass.gravel, 0.6) },
				town = majorClass.walk > 0,
			})
		end
	end
	local gores = {}
	for _, r in data.roads do
		if r.parts[1].class == "ramp" then
			table.insert(gores, { road = r.id, rows = Junctions.gore(r) })
		end
	end
	local sites = {}
	for i, site in data.sites do
		local corners = {}
		for k, c in { { site.u0, 0 }, { site.u1, 0 }, { site.u1, site.v1 }, { site.u0, site.v1 } } do
			local x, z = Sites.at(site, c[1], c[2])
			corners[k] = { round(x), round(z) }
		end
		sites[i] = {
			id = site.id,
			name = site.name,
			kind = site.kind,
			address = site.address,
			serves = site.serves,
			spawn = site.spawn,
			y = round(site.y),
			corners = corners,
			x = round(site.x),
			z = round(site.z),
			ux = site.ux,
			uz = site.uz,
			vx = site.vx,
			vz = site.vz,
			pads = site.pads,
			buildings = site.buildings,
			stop = site.stop,
			spots = site.spots,
		}
	end

	-- Ground heights and cover on an 8-stud grid, for the map picture
	local STEP = 8
	local n = if ground then data.half * 2 // STEP else 0
	local heights, cover, crops = buffer.create(n * n * 4), buffer.create(n * n), buffer.create(n * n) -- crops: 1 standing corn, 2 cut
	local CODE: { [string]: number } =
		{ hay = 1, corn = 2, pasture = 3, woods = 4, brush = 5, village = 6 }
	for j = 0, n - 1 do
		for i = 0, n - 1 do
			local x, z = -data.half + (i + 0.5) * STEP, -data.half + (j + 0.5) * STEP
			local h = data.height(x, z)
			local level = data.water(x, z)
			buffer.writef32(heights, (j * n + i) * 4, h)
			buffer.writeu8(
				cover,
				j * n + i,
				if level and level > h then 9 else CODE[Land.useAt(x, z)]
			)
			if Land.useAt(x, z) == "corn" and data.material(x, z, h, 0) == "Mud" and Land.riverDist(x, z) > 130 then
				buffer.writeu8(crops, j * n + i, if Land.cut(x, z) then 2 else 1)
			end
		end
	end
	return {
		["county.json"] = serde.encode("json", {
			name = data.name,
			half = data.half,
			grid = n,
			step = STEP,
			roads = roads,
			legs = legs,
			gores = gores,
			sites = sites,
			rails = scenery.rails,
			scenery = {
				trees = scenery.trees,
				lines = scenery.lines,
				poles = scenery.poles,
				structures = scenery.structures,
			},
			signs = County.signs(),
			zones = data.zones,
		}),
		["heights.bin"] = heights,
		["cover.bin"] = cover,
		["crops.bin"] = crops,
	}
end
